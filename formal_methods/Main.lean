import Lean
import ScheduleVerifier
open Lean

def main : IO Unit := do
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  let input ← stdin.getLine
  let parsed : Except String VerificationRequest := (Json.parse input).bind fromJson?
  match parsed with
  | .error err =>
    let result : VerificationResult := { valid := false, violations := ["Invalid input: " ++ err] }
    stdout.putStrLn (toJson result).compress
  | .ok request =>
    stdout.putStrLn (toJson (verifySchedule request)).compress
