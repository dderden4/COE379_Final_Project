
import json
from pathlib import Path

from course_planner.models import Course, Section, Meeting


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "data/sample/sample_courses.json"

SEMESTER = "Fall 2026"

MWF = ["M", "W", "F"]
TTH = ["T", "TH"]


def create_course(
    course_id,
    title,
    description,
    credit_hours,
    prerequisites,
    section_id,
    days,
    start_time,
    end_time
) -> Course:
    """Create a course with one section and one meeting."""

    department = "ECE" if course_id.startswith("ECE") else "M"

    meeting = Meeting(
        days=days,
        start_time=start_time,
        end_time=end_time
    )

    section = Section(
        section_id=section_id,
        status="open",
        meetings=[meeting]
    )

    course = Course(
        course_id=course_id,
        department=department,
        title=title,
        description=description,
        credit_hours=credit_hours,
        semester=SEMESTER,
        prerequisites=prerequisites,
        sections=[section]
    )

    return course


def generate_courses() -> list[Course]:
    """Generate a synthetic ECE and mathematics catalog."""

    courses = [

        # =====================================
        # LOWER-DIV ECE COURSES
        # =====================================

        create_course(
            "ECE302",
            "Introduction to Electrical Engineering",
            "Introduction to electrical circuits, voltage, "
            "current, resistance, and basic engineering analysis.",
            3, [], "10001",
            MWF, "08:00", "08:50"
        ),

        create_course(
            "ECE306",
            "Introduction to Computing",
            "Computer organization, binary arithmetic, "
            "assembly language, and programming fundamentals.",
            3, [], "10002",
            MWF, "09:00", "09:50"
        ),

        create_course(
            "ECE312",
            "Software Design and Implementation I",
            "Programming in C and C++, data structures, "
            "memory management, and software design.",
            3, [["ECE306"]], "10003",
            TTH, "09:30", "10:45"
        ),

        create_course(
            "ECE313",
            "Linear Systems and Signals",
            "Continuous and discrete-time signals, Fourier "
            "analysis, convolution, sampling, and LTI systems.",
            3, [["ECE302", "M427J"]], "10004",
            MWF, "10:00", "10:50"
        ),

        create_course(
            "ECE319K",
            "Introduction to Embedded Systems",
            "Microcontrollers, embedded C programming, "
            "interrupts, timers, and hardware interfaces.",
            3, [["ECE306"]], "10005",
            TTH, "11:00", "12:15"
        ),

        create_course(
            "ECE411",
            "Circuit Theory",
            "Circuit analysis, transient response, "
            "AC circuits, and frequency-domain methods.",
            4, [["ECE302", "M408D"]], "10006",
            MWF, "11:00", "11:50"
        ),

        create_course(
            "ECE316",
            "Digital Logic Design",
            "Boolean algebra, combinational logic, sequential "
            "circuits, registers, and finite state machines.",
            3, [["ECE306"]], "10007",
            MWF, "13:00", "13:50"
        ),

        # =====================================
        # UPPER-DIV ECE COURSES
        # =====================================

        create_course(
            "ECE325",
            "Electromagnetic Engineering",
            "Electric and magnetic fields, Maxwell equations, "
            "transmission lines, and electromagnetic waves.",
            3, [["ECE411", "M427J"]], "10008",
            TTH, "12:30", "13:45"
        ),

        create_course(
            "ECE351K",
            "Probability and Random Processes",
            "Probability theory, random variables, distributions, "
            "expectation, and stochastic processes.",
            3, [["M408D"]], "10009",
            MWF, "10:00", "10:50"
        ),

        create_course(
            "ECE360C",
            "Algorithms",
            "Algorithm analysis, sorting, searching, graphs, "
            "dynamic programming, and computational complexity.",
            3, [["ECE312", "M325K"]], "10010",
            TTH, "14:00", "15:15"
        ),

        create_course(
            "ECE360N",
            "Computer Architecture",
            "Processor organization, instruction sets, pipelining, "
            "caches, memory hierarchies, and performance.",
            3, [["ECE312", "ECE316"]], "10011",
            MWF, "14:00", "14:50"
        ),

        create_course(
            "ECE445L",
            "Embedded Systems Design Laboratory",
            "Real-time embedded system design, hardware "
            "interfacing, sensors, and microcontroller applications.",
            4, [["ECE319K", "ECE312"]], "10013",
            TTH, "15:30", "16:45"
        ),

        create_course(
            "ECE445S",
            "Real-Time Digital Signal Processing Laboratory",
            "Digital filters, adaptive filtering, modulation, "
            "communication systems, and real-time DSP.",
            4,
            [["ECE313", "ECE319K"], ["ECE313", "ECE312"]],
            "10014",
            TTH, "11:00", "12:15"
        ),

        create_course(
            "ECE460M",
            "Digital Systems Design Using HDL",
            "Verilog, SystemVerilog, RTL design, FPGA "
            "implementation, synthesis, and verification.",
            4, [["ECE316"]], "10015",
            MWF, "13:00", "13:50"
        ),


        # =====================================
        # MATH COURSES
        # =====================================

        create_course(
            "M408C",
            "Differential and Integral Calculus",
            "Limits, derivatives, integrals, and applications "
            "of single-variable calculus.",
            4, [], "20001",
            MWF, "08:00", "08:50"
        ),

        create_course(
            "M408D",
            "Sequences, Series, and Multivariable Calculus",
            "Infinite series, vectors, partial derivatives, "
            "and multivariable integration.",
            4, [["M408C"]], "20002",
            MWF, "09:00", "09:50"
        ),

        create_course(
            "M325K",
            "Discrete Mathematics",
            "Logic, proofs, sets, relations, combinatorics, "
            "graph theory, and discrete structures.",
            3, [], "20003",
            TTH, "09:30", "10:45"
        ),

        create_course(
            "M340L",
            "Matrices and Matrix Calculations",
            "Linear algebra, matrix operations, vector spaces, "
            "eigenvalues, and eigenvectors.",
            3, [["M408C"]], "20004",
            MWF, "11:00", "11:50"
        ),

        create_course(
            "M427J",
            "Differential Equations with Linear Algebra",
            "Ordinary differential equations, linear systems, "
            "Laplace transforms, and matrix methods.",
            4, [["M408D"]], "20005",
            TTH, "12:30", "13:45"
        ),

        create_course(
            "M361",
            "Theory of Functions of a Complex Variable",
            "Complex differentiation, analytic functions, "
            "contour integration, Laurent series, and residues.",
            3, [["M408D"]], "20006",
            MWF, "14:00", "14:50"
        )
    ]

    return courses


def save_courses(courses: list[Course], output_path: Path):
    """Convert Course objects into JSON and save them."""

    output_path.parent.mkdir(parents=True, exist_ok=True)

    data = [
        course.model_dump(mode="json")
        for course in courses
    ]

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Saved {len(courses)} courses.")
    print(f"Output: {output_path}")


def main():
    courses = generate_courses()
    save_courses(courses, OUTPUT_PATH)


if __name__ == "__main__":
    main()
