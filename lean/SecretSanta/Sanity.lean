import SecretSanta.Defs
open SecretSanta
-- Table 1: p_1..p_6 = 1, 0, 1/4, 5/36, 19/144, 203/1800 ; n!(n-1)!p_n = 1,0,3,20,380,9744
#eval (List.range 6).map derSum
#eval (List.range 8).map esymmForm
#eval (List.range 8).map stirlingForm
#eval (List.range 8).map intForm
#eval (List.range 5).map fun m => (Matrix.permanent (A m)) / ((m+1).factorial : ℚ)
#eval (List.range 5).map fun m => (List.range (m+1)).map (rookSum (E m))
