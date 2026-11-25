//! Monte Carlo simulation of the Secret Santa process, following the literal rule:
//! person i draws a uniformly random paper from the bag; if it is their own, they
//! put it back and draw again. The draw fails if person n faces only paper n.
//!
//! Usage: santa-sim <runs_per_n> <seed> <n1> <n2> ...
//! Prints CSV lines: n,runs,failures.  No external crates; RNG is xoshiro256++.

use std::env;
use std::thread;

struct Rng { s: [u64; 4] }

impl Rng {
    fn new(seed: u64) -> Self {
        let mut z = seed;
        let mut sm = || { // splitmix64
            z = z.wrapping_add(0x9E3779B97F4A7C15);
            let mut x = z;
            x = (x ^ (x >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
            x = (x ^ (x >> 27)).wrapping_mul(0x94D049BB133111EB);
            x ^ (x >> 31)
        };
        Rng { s: [sm(), sm(), sm(), sm()] }
    }
    #[inline]
    fn next(&mut self) -> u64 {
        let s = &mut self.s;
        let r = (s[0].wrapping_add(s[3])).rotate_left(23).wrapping_add(s[0]);
        let t = s[1] << 17;
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
        s[2] ^= t; s[3] = s[3].rotate_left(45);
        r
    }
    /// Unbiased uniform integer in [0, k) (Lemire's method).
    #[inline]
    fn below(&mut self, k: u64) -> u64 {
        let mut m = (self.next() as u128) * (k as u128);
        if (m as u64) < k {
            let thr = k.wrapping_neg() % k;
            while (m as u64) < thr { m = (self.next() as u128) * (k as u128); }
        }
        (m >> 64) as u64
    }
}

/// One draw; returns true on failure. `bag` holds the papers still in the bag
/// (0-based names, so person i owns paper i and the last person is n-1).
fn one_draw(n: usize, rng: &mut Rng, bag: &mut Vec<u32>) -> bool {
    bag.clear();
    bag.extend(0..n as u32);
    for i in 0..n - 1 {
        let x = loop {
            let j = rng.below(bag.len() as u64) as usize;
            if bag[j] as usize != i { break j; } // own paper: put back, redraw
        };
        bag.swap_remove(x);
    }
    bag[0] as usize == n - 1
}

fn main() {
    let args: Vec<String> = env::args().collect();
    let runs: u64 = args[1].parse().unwrap();
    let seed: u64 = args[2].parse().unwrap();
    let ns: Vec<usize> = args[3..].iter().map(|s| s.parse().unwrap()).collect();
    // Each thread's seed depends on its index, so the output is reproducible only for a
    // fixed thread count. run.sh pins SANTA_THREADS=8, the value used for sim.csv.
    let threads: u64 = env::var("SANTA_THREADS")
        .ok()
        .and_then(|v| v.parse().ok())
        .unwrap_or_else(|| thread::available_parallelism().map(|x| x.get()).unwrap_or(1) as u64);
    println!("n,runs,failures");
    for &n in &ns {
        let handles: Vec<_> = (0..threads).map(|t| {
            let share = runs / threads + if t < runs % threads { 1 } else { 0 };
            let s = seed ^ ((n as u64) << 20) ^ (t.wrapping_mul(0x9E3779B97F4A7C15));
            thread::spawn(move || {
                let mut rng = Rng::new(s);
                let mut bag = Vec::with_capacity(n);
                (0..share).filter(|_| one_draw(n, &mut rng, &mut bag)).count() as u64
            })
        }).collect();
        let fails: u64 = handles.into_iter().map(|h| h.join().unwrap()).sum();
        println!("{n},{runs},{fails}");
    }
}
