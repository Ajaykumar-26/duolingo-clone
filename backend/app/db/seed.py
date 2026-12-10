from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.course import Course
from app.models.unit import Unit
from app.models.skill import Skill
from app.models.lesson import Lesson
from app.models.exercise import Exercise
from app.services.gamification_service import seed_achievements


COURSE_DATA = {
    "title": "English Basics",
    "description": "Build practical English vocabulary and conversation skills.",
    "source_language": "Telugu",
    "target_language": "English",
    "is_active": True,
}

UNIT_DATA = [
    ("Getting Started", "Start with greetings, introductions, and common phrases.", 1),
    ("Everyday Words", "Learn useful words for numbers, food, and drinks.", 2),
    ("Simple Conversations", "Practice questions and everyday conversations.", 3),
]

SKILL_LESSONS = [
    (
        "Getting Started",
        "Greetings",
        "Greet people and say goodbye.",
        1,
        [
            (
                "Hello and Goodbye",
                1,
                [
                    ("హలో", "hello", "The common English greeting."),
                    ("వెళ్లు", "goodbye", "Used when leaving."),
                    ("మరలా కలుద్దాం", "see you", "Used when you expect to meet again."),
                ],
            ),
            (
                "Polite Greetings",
                2,
                [
                    ("శుభోదయం", "good morning", "A greeting used in the morning."),
                    ("శుభరాత్రి", "good night", "A farewell used at bedtime."),
                    ("ధన్యవాదాలు", "thank you", "Used to show gratitude."),
                ],
            ),
        ],
    ),
    (
        "Getting Started",
        "Introductions",
        "Introduce yourself and ask for names.",
        2,
        [
            (
                "My Name Is",
                1,
                [
                    ("నా పేరు రవి", "my name is ravi", "Use this pattern to introduce your name."),
                    ("మీ పేరు ఏమిటి", "what is your name", "A question for someone's name."),
                    ("సంతోషంగా కలిశాను", "nice to meet you", "A polite introduction phrase."),
                ],
            ),
            (
                "Where Are You From",
                2,
                [
                    ("నువ్వు ఎక్కడి వాడివి", "where are you from", "Ask about someone's origin."),
                    ("నేను భారతదేశం నుండి వచ్చాను", "i am from india", "Tell someone where you are from."),
                    ("నేను విద్యార్థిని", "i am a student", "Describe yourself."),
                ],
            ),
        ],
    ),
    (
        "Getting Started",
        "Common Expressions",
        "Learn everyday polite expressions.",
        3,
        [
            (
                "Please and Sorry",
                1,
                [
                    ("దయచేసి", "please", "A polite request word."),
                    ("క్షమించండి", "sorry", "Used to apologize."),
                    ("అద్భుతం", "great", "Used to show that something is good."),
                ],
            ),
            (
                "Useful Reactions",
                2,
                [
                    ("అవును", "yes", "Agree with a statement."),
                    ("కాదు", "no", "Disagree with a statement."),
                    ("నాకు అర్థమైంది", "i understand", "Say that you understood."),
                ],
            ),
        ],
    ),
    (
        "Everyday Words",
        "Numbers",
        "Count from one to ten.",
        1,
        [
            (
                "Numbers One to Five",
                1,
                [
                    ("ఒకటి", "one", "The number 1."),
                    ("రెండు", "two", "The number 2."),
                    ("మూడు", "three", "The number 3."),
                ],
            ),
            (
                "Numbers Six to Ten",
                2,
                [
                    ("ఆరు", "six", "The number 6."),
                    ("ఏడు", "seven", "The number 7."),
                    ("పది", "ten", "The number 10."),
                ],
            ),
        ],
    ),
    (
        "Everyday Words",
        "Food and Drinks",
        "Name common foods and drinks.",
        2,
        [
            (
                "Breakfast Foods",
                1,
                [
                    ("పాలు", "milk", "A white drink from an animal."),
                    ("రొట్టె", "bread", "A baked food often eaten for breakfast."),
                    ("అండా", "egg", "A common protein-rich breakfast food."),
                ],
            ),
            (
                "Drinks and Meals",
                2,
                [
                    ("నీరు", "water", "The drink needed for life."),
                    ("చాకు", "tea", "A drink made by infusing leaves."),
                    ("భోజనం", "meal", "Food eaten at a set time."),
                ],
            ),
        ],
    ),
    (
        "Simple Conversations",
        "Everyday Questions",
        "Ask and answer simple questions.",
        1,
        [
            (
                "Asking How",
                1,
                [
                    ("మీరు ఎలా ఉన్నారు", "how are you", "Ask about someone's wellbeing."),
                    ("నేను బాగున్నాను", "i am fine", "Answer positively about your wellbeing."),
                    ("ఎంత సమయం", "what time", "Ask for the time."),
                ],
            ),
            (
                "Basic Information",
                2,
                [
                    ("ఇది ఎంత", "how much is this", "Ask the price of something."),
                    ("ఇది ఏమిటి", "what is this", "Ask for the name of an item."),
                    ("ఎక్కడ ఉంది", "where is it", "Ask for a location."),
                ],
            ),
        ],
    ),
]


def get_or_create_course(db: Session) -> Course:
    course = (
        db.query(Course)
        .filter(
            Course.title == COURSE_DATA["title"],
            Course.source_language == COURSE_DATA["source_language"],
            Course.target_language == COURSE_DATA["target_language"],
        )
        .first()
    )
    if course is None:
        course = Course(**COURSE_DATA)
        db.add(course)
        db.flush()
    return course


def get_or_create_unit(db: Session, course: Course, title: str, description: str, order: int) -> Unit:
    unit = (
        db.query(Unit)
        .filter(Unit.course_id == course.id, Unit.title == title)
        .first()
    )
    if unit is None:
        unit = Unit(
            title=title,
            description=description,
            order=order,
            course_id=course.id,
        )
        db.add(unit)
        db.flush()
    return unit


def get_or_create(db: Session, model, filters: dict, values: dict):
    record = db.query(model).filter_by(**filters).first()
    if record is None:
        record = model(**filters, **values)
        db.add(record)
        db.flush()
    return record


def exercise_set(vocabulary: list[tuple[str, str, str]], lesson_id: int) -> list[dict]:
    telugu, english, explanation = vocabulary[0]
    distractors = [item[1] for item in vocabulary[1:]]
    options = [english] + distractors

    matching = {
        pair[0]: pair[1]
        for pair in vocabulary
    }
    matching_answer = "|".join(
        f"{telugu_word}={english_word}"
        for telugu_word, english_word, _ in vocabulary
    )
    return [
        {
            "question": f"Which English word means '{telugu}'?",
            "exercise_type": "multiple_choice",
            "options": options,
            "correct_answer": english,
            "explanation": explanation,
            "order": 1,
            "lesson_id": lesson_id,
        },
        {
            "question": f"Translate '{telugu}' into English.",
            "exercise_type": "translation",
            "options": None,
            "correct_answer": english,
            "explanation": f"In English, '{telugu}' means '{english}'.",
            "order": 2,
            "lesson_id": lesson_id,
        },
        {
            "question": f"Build the English phrase: '{telugu}'",
            "exercise_type": "word_bank",
            "options": english.split(),
            "correct_answer": english,
            "explanation": explanation,
            "order": 3,
            "lesson_id": lesson_id,
        },
        {
            "question": f"Complete: 'The English word for {telugu} is ____.'",
            "exercise_type": "fill_in_the_blank",
            "options": options,
            "correct_answer": english,
            "explanation": explanation,
            "order": 4,
            "lesson_id": lesson_id,
        },
        {
            "question": "Match each Telugu phrase with its English meaning.",
            "exercise_type": "matching_pairs",
            "options": matching,
            "correct_answer": matching_answer,
            "explanation": "Each Telugu phrase is paired with its direct English meaning.",
            "order": 5,
            "lesson_id": lesson_id,
        },
        {
            "question": f"Type the English meaning of '{telugu}'.",
            "exercise_type": "type_answer",
            "options": None,
            "correct_answer": english,
            "explanation": explanation,
            "order": 6,
            "lesson_id": lesson_id,
        },
    ]


def seed_database(db: Session) -> dict[str, int]:
    course = get_or_create_course(db)
    seed_achievements(db)

    unit_records = {}
    for title, description, order in UNIT_DATA:
        unit_records[title] = get_or_create_unit(
            db,
            course,
            title,
            description,
            order,
        )

    for unit_title, skill_title, skill_description, skill_order, lessons in SKILL_LESSONS:
        unit = unit_records[unit_title]
        skill = get_or_create(
            db,
            Skill,
            {"title": skill_title, "unit_id": unit.id},
            {"description": skill_description, "order": skill_order},
        )

        for lesson_title, lesson_order, vocabulary in lessons:
            lesson = get_or_create(
                db,
                Lesson,
                {"title": lesson_title, "skill_id": skill.id},
                {"order": lesson_order},
            )

            for exercise_data in exercise_set(vocabulary, lesson.id):
                get_or_create(
                    db,
                    Exercise,
                    {
                        "lesson_id": lesson.id,
                        "order": exercise_data["order"],
                    },
                    {
                        key: value
                        for key, value in exercise_data.items()
                        if key not in {"lesson_id", "order"}
                    },
                )

    db.commit()

    return {
        "courses": db.query(Course).filter(Course.id == course.id).count(),
        "units": db.query(Unit).filter(Unit.course_id == course.id).count(),
        "skills": db.query(Skill).join(Unit).filter(Unit.course_id == course.id).count(),
        "lessons": db.query(Lesson).join(Skill).join(Unit).filter(Unit.course_id == course.id).count(),
        "exercises": (
            db.query(Exercise)
            .join(Lesson)
            .join(Skill)
            .join(Unit)
            .filter(Unit.course_id == course.id)
            .count()
        ),
    }


def seed() -> dict[str, int]:
    db = SessionLocal()
    try:
        counts = seed_database(db)
        return counts
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print(seed())
