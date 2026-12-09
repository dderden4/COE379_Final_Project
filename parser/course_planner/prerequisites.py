from itertools import product
from copy import deepcopy


def ANY(*course_ids: str) -> list[list[str]]:
    """At least one of the listed courses."""

    return [[course_id] for course_id in course_ids]


def ALL(*requirements) -> list[list[str]]:
    """All requirement groups must be satisfied."""

    groups = [
        [[requirement]]
        if isinstance(requirement, str)
        else requirement
        for requirement in requirements
    ]

    return [
        list(dict.fromkeys(
            course_id
            for group in combination
            for course_id in group
        ))
        for combination in product(*groups)
    ]


def OR(*requirements) -> list[list[str]]:
    """At least one alternative must be satisfied."""

    return [
        group
        for requirement in requirements
        for group in requirement
    ]


INTRO_COMPUTING = ANY(
    "BME306",
    "ECE306",
    "ECE306H"
)

SOFTWARE_I = ANY(
    "ECE312",
    "ECE312H"
)

EMBEDDED = ANY(
    "ECE319K",
    "ECE319H"
)

CIRCUITS = ANY(
    "ECE411",
    "ECE411H"
)

SIGNALS = ANY(
    "ECE313",
    "ECE313H"
)

DIFFERENTIAL_EQUATIONS = ANY(
    "M427J",
    "M427K"
)

LINEAR_ALGEBRA = ANY(
    "M340L",
    "M311"
)

PHYSICS = OR(
    ANY("PHY303E"),
    ALL(
        "PHY303L",
        ANY("PHY105N", "PHY103N")
    )
)

PROBABILITY = ANY(
    "BME335",
    "ECE351K",
    "ECE351H"
)

DATA_SCIENCE_PROBABILITY = ANY(
    "BME335",
    "ECE351K",
    "ECE351H",
    "M362K"
)

ENGINEERING_COMMUNICATION = ANY(
    "ASE333T",
    "BME333T",
    "CHE333T",
    "CE333T",
    "ECE333T",
    "ES333T",
    "ME333T",
    "PGE333T",
    "BA324H"
)

DESIGN_LABS = ANY(
    "ECE438",
    "ECE440",
    "ECE445L",
    "ECE445S",
    "ECE460J",
    "ECE461L",
    "ECE462L",
    "ECE468L",
    "ECE368L",
    "ECE471C"
)


# ==========================================================
# SPRING 2027 PREREQUISITE OVERRIDES
# ==========================================================
#
# Outer list: OR
# Inner list: AND
#
# []   = No enforced prerequisites
# None = Unknown or unparsed prerequisites
#
# Grade requirements, standing, instructor consent,
# and concurrent registration requirements are ignored.
#
# Legacy Electrical Engineering (EE) course identifiers
# are mapped to Electrical and Computer Engineering (ECE).
# ==========================================================

PREREQUISITE_OVERRIDES = {

    # ------------------------------------------------------
    # INTRODUCTORY COURSES
    # ------------------------------------------------------

    "ECE402": [],
    "ECE306": [],
    "ECE406": [],

    "ECE411": ANY(
        "ECE302",
        "ECE302H"
    ),

    "ECE312": ALL(
        INTRO_COMPUTING,
        EMBEDDED
    ),

    "ECE412": ALL(
        INTRO_COMPUTING,
        EMBEDDED
    ),

    "ECE312H": INTRO_COMPUTING,

    "ECE412H": INTRO_COMPUTING,

    "ECE313": ALL(
        ANY("ECE302", "ECE302H"),
        DIFFERENTIAL_EQUATIONS
    ),

    "ECE316": ANY(
        "BME306",
        "CS429",
        "ECE306",
        "ECE306H"
    ),

    "ECE319H": INTRO_COMPUTING,

    "ECE419H": INTRO_COMPUTING,

    "ECE319K": OR(
        INTRO_COMPUTING,
        ALL("ME340", "ME140L")
    ),

    "ECE419K": OR(
        INTRO_COMPUTING,
        ALL("ME340", "ME140L")
    ),

    "ECE422C": SOFTWARE_I,


    # ------------------------------------------------------
    # ELECTROMAGNETICS AND ELECTRONICS
    # ------------------------------------------------------

    "ECE325": ALL(
        CIRCUITS,
        DIFFERENTIAL_EQUATIONS,
        PHYSICS
    ),

    "ECE325K": ANY("ECE325"),

    "ECE334M": ALL(
        DIFFERENTIAL_EQUATIONS,
        PHYSICS
    ),

    "ECE438": ANY(
        "BME311",
        "ECE411",
        "ECE411H"
    ),

    "ECE438K": ANY("ECE438"),

    "ECE339": ALL(
        DIFFERENTIAL_EQUATIONS,
        PHYSICS
    ),

    "ECE440": ALL(
        DIFFERENTIAL_EQUATIONS,
        PHYSICS
    ),


    # ------------------------------------------------------
    # EMBEDDED SYSTEMS AND SIGNAL PROCESSING
    # ------------------------------------------------------

    "ECE445L": ALL(
        SOFTWARE_I,
        EMBEDDED,
        OR(
            ALL(CIRCUITS, SIGNALS),
            ALL("BME311", "BME343"),
            ANY("ME348E")
        )
    ),

    "ECE445M": ALL(
        ANY("ECE306", "ECE306H"),
        SOFTWARE_I,
        EMBEDDED
    ),

    "ECE351H": DIFFERENTIAL_EQUATIONS,

    "ECE351K": DIFFERENTIAL_EQUATIONS,

    "ECE351M": ANY(
        "BME343",
        "ECE313",
        "ECE313H"
    ),


    # ------------------------------------------------------
    # COMPUTER ENGINEERING
    # ------------------------------------------------------

    "ECE360C": ALL(
        SOFTWARE_I,
        ANY("M325K", "CS311", "CS311H")
    ),

    "ECE360F": ANY(
        "CS314",
        "CS314H",
        "ECE422C"
    ),

    "ECE460N": OR(
        ALL(
            ANY("CS312", "CS312H"),
            ANY("CS429", "CS429H")
        ),
        ALL(
            ANY("ECE306", "ECE306H"),
            SOFTWARE_I,
            EMBEDDED
        )
    ),

    "ECE360P": ALL(
        "ECE422C",
        "ECE360C"
    ),

    "ECE461L": ALL(
        ANY("CS314", "CS314H", "ECE422C"),
        "M325K"
    ),

    "ECE461P": ALL(
        LINEAR_ALGEBRA,
        ANY("BME343", "ECE313", "ECE313H"),
        DATA_SCIENCE_PROBABILITY
    ),

    "ECE361Q": ANY(
        "CS312",
        "CS312H",
        "ECE312",
        "ECE312H"
    ),

    "ECE461S": ALL(
        SOFTWARE_I,
        EMBEDDED,
        "M325K"
    ),

    "ECE461T": OR(
        ALL(
            ANY("ECE306", "ECE306H"),
            SOFTWARE_I
        ),
        ALL(
            ANY("CS429", "CS429H"),
            ANY("CS312", "CS312H")
        )
    ),


    # ------------------------------------------------------
    # CONTROLS, POWER, AND COMMUNICATIONS
    # ------------------------------------------------------

    "ECE362K": ALL(
        SIGNALS,
        "M340L"
    ),

    "ECE462L": CIRCUITS,

    "ECE363M": ANY("ECE325"),

    "ECE468L": CIRCUITS,

    "ECE372N": ALL(
        LINEAR_ALGEBRA,
        ANY("BME343", "ECE313", "ECE313H"),
        DATA_SCIENCE_PROBABILITY
    ),


    # ------------------------------------------------------
    # DESIGN AND PROFESSIONAL COURSES
    # ------------------------------------------------------

    "ECE333T": ALL(
        "RHE306",
        EMBEDDED
    ),

    "ECE364D": ENGINEERING_COMMUNICATION,

    "ECE464H": ALL(
        "ECE364D",
        DESIGN_LABS
    ),

    "ECE464K": ALL(
        "ECE364D",
        DESIGN_LABS
    ),

    "ECE379K": ANY(
        "ECE312",
        "ECE312H",
        "ECE313",
        "ECE313H"
    ),


    # ------------------------------------------------------
    # GRADUATE COURSES
    # Standing and consent requirements are not enforced.
    # ------------------------------------------------------

    "ECE382C": [],
    "ECE382M": [],
    "ECE383L": [],
    "ECE383V": [],
    "ECE384N": [],
    "ECE390V": [],
    "ECE392L": [],
    "ECE394": [],
    "ECE394L": [],
    "ECE396M": [],

    "ECE698A": [],

    "ECE698B": ANY("ECE698A"),

    "ECE398R": [],
}


def parse_prerequisites(
    raw_text: str | None,
    course_id: str
) -> list[list[str]] | None:
    """
    Return the encoded prerequisites for a course.

    Returns:
        list[list[str]]: OR groups containing AND requirements.
        []: No enforced prerequisites.
        None: Unknown or unparsed prerequisites.
    """

    course_id = course_id.upper().replace(" ", "")

    # Check manually defined prerequisite overrides.
    if course_id in PREREQUISITE_OVERRIDES:
        return deepcopy(
            PREREQUISITE_OVERRIDES[course_id]
        )

    # Missing text does not imply no prerequisites.
    if raw_text is None:
        return None

    text = raw_text.strip().lower().rstrip(".")

    # Explicitly unrestricted courses.
    if text in {
        "none",
        "no prerequisites",
        "no prerequisite"
    }:
        return []

    # Unknown prerequisite expression.
    return None


if __name__ == "__main__":

    examples = [
        "ECE306",
        "ECE312",
        "ECE313",
        "ECE319K",
        "ECE351K",
        "ECE445L",
        "ECE460N",
        "ECE461S",
        "ECE461T",
        "ECE464K",
        "ECE460M"
    ]

    print("PREREQUISITE PARSER TEST")
    print("-" * 50)

    for course_id in examples:

        result = parse_prerequisites(
            None,
            course_id
        )

        print(f"\n{course_id}")

        if result is None:
            print("Unparsed prerequisites")

        elif not result:
            print("No encoded prerequisites")

        else:
            print(f"Alternative groups: {len(result)}")

            for group in result:
                print("  " + " AND ".join(group))

    print("\nSUMMARY")
    print("-" * 50)

    print(
        "Courses with manual overrides:",
        len(PREREQUISITE_OVERRIDES)
    )

    print(
        "Courses with enforced prerequisites:",
        sum(
            bool(requirements)
            for requirements
            in PREREQUISITE_OVERRIDES.values()
        )
    )

    print(
        "Courses without enforced prerequisites:",
        sum(
            not requirements
            for requirements
            in PREREQUISITE_OVERRIDES.values()
        )
    )
        