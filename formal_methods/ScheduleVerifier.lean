import Lean
open Lean

structure Meeting where
  day : Nat
  startTime : Nat
  endTime : Nat
  deriving Repr, FromJson, ToJson

structure Course where
  sectionId : String
  courseId : String
  creditHours : Nat
  prerequisites : List String
  meetings : List Meeting
  deriving Repr, FromJson, ToJson

structure Student where
  completedCourses : List String
  minCredits : Nat
  maxCredits : Nat
  deriving Repr, FromJson, ToJson

structure VerificationRequest where
  student : Student
  catalog : List Course
  candidateSchedule : List String
  deriving Repr, FromJson, ToJson

structure VerificationResult where
  valid : Bool
  violations : List String
  deriving Repr, FromJson, ToJson

-- Prerequisites
def PrerequisitesSatisfied (student : Student) (course : Course) : Prop :=
  ∀ p ∈ course.prerequisites, p ∈ student.completedCourses

def checkPrerequisites (student : Student) (course : Course) : Bool :=
  course.prerequisites.all (fun p => student.completedCourses.contains p)

theorem checkPrerequisites_correct (student : Student) (course : Course) :
    checkPrerequisites student course = true ↔ PrerequisitesSatisfied student course := by
  simp [checkPrerequisites, PrerequisitesSatisfied]

def SchedulePrerequisitesSatisfied (student : Student) (schedule : List Course) : Prop :=
  ∀ c ∈ schedule, PrerequisitesSatisfied student c

def checkAllPrerequisites (student : Student) (schedule : List Course) : Bool :=
  schedule.all (checkPrerequisites student)

theorem checkAllPrerequisites_correct (student : Student) (schedule : List Course) :
    checkAllPrerequisites student schedule = true ↔ SchedulePrerequisitesSatisfied student schedule := by
  simp [checkAllPrerequisites, SchedulePrerequisitesSatisfied, checkPrerequisites_correct]

-- Credit hours
def totalCredits (schedule : List Course) : Nat :=
  schedule.foldl (fun total course => total + course.creditHours) 0

def CreditHoursValid (student : Student) (schedule : List Course) : Prop :=
  student.minCredits ≤ totalCredits schedule ∧ totalCredits schedule ≤ student.maxCredits

def checkCredits (student : Student) (schedule : List Course) : Bool :=
  decide (student.minCredits ≤ totalCredits schedule ∧ totalCredits schedule ≤ student.maxCredits)

theorem checkCredits_correct (student : Student) (schedule : List Course) :
    checkCredits student schedule = true ↔ CreditHoursValid student schedule := by
  simp [checkCredits, CreditHoursValid]

-- Scheduling conflicts
def Overlap (a b : Meeting) : Prop :=
  a.day = b.day ∧ a.startTime < b.endTime ∧ b.startTime < a.endTime

def meetingsOverlap (a b : Meeting) : Bool :=
  decide (a.day = b.day ∧ a.startTime < b.endTime ∧ b.startTime < a.endTime)

theorem meetingsOverlap_correct (a b : Meeting) :
    meetingsOverlap a b = true ↔ Overlap a b := by
  simp [meetingsOverlap, Overlap]

def Conflict (a b : Course) : Prop :=
  ∃ m1 ∈ a.meetings, ∃ m2 ∈ b.meetings, Overlap m1 m2

def coursesConflict (a b : Course) : Bool :=
  a.meetings.any (fun m1 => b.meetings.any (fun m2 => meetingsOverlap m1 m2))

theorem coursesConflict_correct (a b : Course) :
    coursesConflict a b = true ↔ Conflict a b := by
  simp [coursesConflict, Conflict, meetingsOverlap_correct]

def NoConflicts (schedule : List Course) : Prop :=
  schedule.Pairwise (fun a b => ¬ Conflict a b)

def checkNoConflicts : List Course → Bool
  | [] => true
  | c :: rest => !(rest.any (fun other => coursesConflict c other)) && checkNoConflicts rest

theorem checkNoConflicts_correct
    (schedule : List Course) :
    checkNoConflicts schedule = true ↔
    NoConflicts schedule := by
  unfold NoConflicts
  induction schedule with
  | nil =>
      simp [checkNoConflicts]
  | cons c rest ih =>
      simp [checkNoConflicts,
            List.pairwise_cons,
            coursesConflict_correct,
            ih]

-- Duplicate courses
def NoDuplicates (schedule : List Course) : Prop :=
  schedule.Pairwise
    (fun a b => a.courseId ≠ b.courseId)

def checkNoDuplicates : List Course → Bool
  | [] => true
  | c :: rest =>
      (rest.all (fun other =>
        c.courseId != other.courseId))
      && checkNoDuplicates rest

theorem checkNoDuplicates_correct
    (schedule : List Course) :
    checkNoDuplicates schedule = true ↔
    NoDuplicates schedule := by
  unfold NoDuplicates
  induction schedule with
  | nil =>
      simp [checkNoDuplicates]
  | cons c rest ih =>
      simp only [checkNoDuplicates,
        Bool.and_eq_true,
        List.all_eq_true,
        bne_iff_ne,
        List.pairwise_cons,
        ih]

-- Trusted catalog lookup
def findCourse (catalog : List Course) (sectionId : String) : Option Course :=
  catalog.find? (fun c => c.sectionId == sectionId)

def resolveSchedule (catalog : List Course) : List String → Option (List Course)
  | [] => some []
  | id :: rest =>
    match findCourse catalog id with
    | none => none
    | some course =>
      match resolveSchedule catalog rest with
      | none => none
      | some courses => some (course :: courses)

-- Meeting data validation
def MeetingValid (m : Meeting) : Prop :=
  1 ≤ m.day ∧ m.day ≤ 7 ∧ m.startTime < m.endTime ∧ m.endTime ≤ 1440

def checkMeeting (m : Meeting) : Bool :=
  decide (1 ≤ m.day ∧ m.day ≤ 7 ∧ m.startTime < m.endTime ∧ m.endTime ≤ 1440)

theorem checkMeeting_correct (m : Meeting) :
    checkMeeting m = true ↔ MeetingValid m := by
  simp [checkMeeting, MeetingValid]

def ScheduleMeetingsValid (schedule : List Course) : Prop :=
  ∀ c ∈ schedule, ∀ m ∈ c.meetings, MeetingValid m

def checkAllMeetings (schedule : List Course) : Bool :=
  schedule.all (fun c => c.meetings.all checkMeeting)

theorem checkAllMeetings_correct (schedule : List Course) :
    checkAllMeetings schedule = true ↔ ScheduleMeetingsValid schedule := by
  simp [checkAllMeetings, ScheduleMeetingsValid, checkMeeting_correct]

-- Combined specification and verifier
def ValidSchedule (student : Student) (schedule : List Course) : Prop :=
  SchedulePrerequisitesSatisfied student schedule ∧
  CreditHoursValid student schedule ∧ NoConflicts schedule ∧
  NoDuplicates schedule ∧ ScheduleMeetingsValid schedule

def checkSchedule (student : Student) (schedule : List Course) : Bool :=
  checkAllPrerequisites student schedule && checkCredits student schedule &&
  checkNoConflicts schedule && checkNoDuplicates schedule && checkAllMeetings schedule

theorem checkSchedule_correct (student : Student) (schedule : List Course) :
    checkSchedule student schedule = true ↔ ValidSchedule student schedule := by
  simp [checkSchedule, ValidSchedule, checkAllPrerequisites_correct,
    checkCredits_correct, checkNoConflicts_correct, checkNoDuplicates_correct,
    checkAllMeetings_correct, and_assoc]

theorem checkSchedule_sound (student : Student) (schedule : List Course) :
    checkSchedule student schedule = true → ValidSchedule student schedule := by
  exact (checkSchedule_correct student schedule).mp

theorem checkSchedule_complete (student : Student) (schedule : List Course) :
    ValidSchedule student schedule → checkSchedule student schedule = true := by
  exact (checkSchedule_correct student schedule).mpr

-- Diagnostic messages
def prerequisiteViolations (student : Student) (schedule : List Course) : List String :=
  schedule.flatMap (fun course =>
    (course.prerequisites.filter (fun p => !(student.completedCourses.contains p))).map
      (fun p => course.courseId ++ " is missing prerequisite " ++ p))

def creditViolations (student : Student) (schedule : List Course) : List String :=
  let total := totalCredits schedule
  if total < student.minCredits then
    [s!"Total credits ({total}) below minimum ({student.minCredits})"]
  else if total > student.maxCredits then
    [s!"Total credits ({total}) above maximum ({student.maxCredits})"]
  else []

def conflictViolations : List Course → List String
  | [] => []
  | c :: rest =>
    let conflicts := rest.filter (fun other => coursesConflict c other)
    let messages := conflicts.map (fun other => s!"{c.courseId} conflicts with {other.courseId}")
    messages ++ conflictViolations rest

def duplicateViolations : List Course → List String
  | [] => []
  | c :: rest =>
    let messages := if rest.any (fun other => other.courseId == c.courseId) then
      [s!"Duplicate course: {c.courseId}"] else []
    messages ++ duplicateViolations rest

def meetingViolations (schedule : List Course) : List String :=
  schedule.flatMap (fun course =>
    if course.meetings.all checkMeeting then [] else [s!"Invalid meeting times for {course.courseId}"])

def getViolations (student : Student) (schedule : List Course) : List String :=
  prerequisiteViolations student schedule ++ creditViolations student schedule ++
  conflictViolations schedule ++ duplicateViolations schedule ++ meetingViolations schedule

-- Request-level verification
def verifySchedule (request : VerificationRequest) : VerificationResult :=
  match resolveSchedule request.catalog request.candidateSchedule with
  | none => { valid := false, violations := ["Schedule contains an unknown section ID"] }
  | some schedule =>
    { valid := checkSchedule request.student schedule,
      violations := getViolations request.student schedule }

def ValidRequest (request : VerificationRequest) : Prop :=
  ∃ schedule : List Course,
    resolveSchedule request.catalog request.candidateSchedule = some schedule ∧
    ValidSchedule request.student schedule

theorem verifySchedule_sound (request : VerificationRequest) :
    (verifySchedule request).valid = true → ValidRequest request := by
  intro h
  cases heq : resolveSchedule request.catalog request.candidateSchedule with
  | none => simp [verifySchedule, heq] at h
  | some schedule =>
    have hv : checkSchedule request.student schedule = true := by
      simpa [verifySchedule, heq] using h
    exact ⟨schedule, heq, checkSchedule_sound request.student schedule hv⟩
