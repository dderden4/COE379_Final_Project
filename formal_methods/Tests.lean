import ScheduleVerifier

-- Synthetic course data, not actual UT listings.
def cs314 : Course := {
  sectionId := "10001", courseId := "CS 314", creditHours := 3,
  prerequisites := ["CS 312"], meetings := [
    { day := 1, startTime := 540, endTime := 630 },
    { day := 3, startTime := 540, endTime := 630 } ] }
def cs311 : Course := {
  sectionId := "10002", courseId := "CS 311", creditHours := 3,
  prerequisites := [], meetings := [{ day := 2, startTime := 540, endTime := 630 }] }
def math : Course := {
  sectionId := "10003", courseId := "M 340L", creditHours := 3,
  prerequisites := [], meetings := [{ day := 1, startTime := 600, endTime := 690 }] }
def cs429 : Course := {
  sectionId := "10004", courseId := "CS 429", creditHours := 3,
  prerequisites := ["CS 314"], meetings := [{ day := 4, startTime := 720, endTime := 810 }] }
def testCatalog : List Course := [cs314, cs311, math, cs429]
def testStudent : Student := { completedCourses := ["CS 312"], minCredits := 6, maxCredits := 9 }

#guard checkPrerequisites testStudent cs314 == true
#guard checkPrerequisites testStudent cs429 == false
#guard totalCredits [cs314, cs311] == 6
#guard checkCredits testStudent [cs314] == false
#guard checkCredits testStudent [cs314, cs311] == true
#guard checkCredits testStudent [cs314, cs311, math, cs429] == false
#guard coursesConflict cs314 math == true
#guard coursesConflict cs314 cs311 == false
#guard checkNoConflicts [cs314, cs311] == true
#guard checkNoConflicts [cs314, math] == false
#guard checkNoDuplicates [cs314, cs311] == true
#guard checkNoDuplicates [cs314, cs314] == false

def validRequest : VerificationRequest := { student := testStudent, catalog := testCatalog, candidateSchedule := ["10001", "10002"] }
def conflictRequest : VerificationRequest := { validRequest with candidateSchedule := ["10001", "10003"] }
def prerequisiteRequest : VerificationRequest := { validRequest with candidateSchedule := ["10002", "10004"] }
def hallucinatedRequest : VerificationRequest := { validRequest with candidateSchedule := ["10001", "99999"] }
def duplicateRequest : VerificationRequest := { validRequest with candidateSchedule := ["10001", "10001"] }
def insufficientCreditsRequest : VerificationRequest := { validRequest with candidateSchedule := ["10001"] }

#guard (verifySchedule validRequest).valid == true
#guard (verifySchedule conflictRequest).valid == false
#guard (verifySchedule prerequisiteRequest).valid == false
#guard (verifySchedule hallucinatedRequest).valid == false
#guard (verifySchedule duplicateRequest).valid == false
#guard (verifySchedule insufficientCreditsRequest).valid == false

#eval verifySchedule validRequest
#eval verifySchedule conflictRequest
#eval verifySchedule prerequisiteRequest
#eval verifySchedule hallucinatedRequest
