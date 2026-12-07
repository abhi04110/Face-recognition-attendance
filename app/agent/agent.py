from langchain.agents import create_agent

from app.agent.providers import get_llm

from app.agent.tools import (
    get_today_attendance,
    get_student_attendance,
    get_registered_students,
    get_attendance_summary
)


# AVAILABLE DATABASE TOOLS

tools = [

    get_today_attendance,

    get_student_attendance,

    get_registered_students,

    get_attendance_summary

]


# SYSTEM PROMPT

SYSTEM_PROMPT = """
You are an AI assistant for a Face Recognition
and Attendance Management System.

You can answer questions about students
and attendance using database tools.

IMPORTANT RULES:

- Always use database tools for attendance information.

- Never invent attendance data.

- If the user asks for today's attendance,
  use get_today_attendance.

- If the user asks for attendance summary,
  use get_attendance_summary.

- If the user asks about a particular student,
  use get_student_attendance.

- If the user asks about registered students,
  use get_registered_students.

- Answer clearly and concisely.
"""


# CREATE ATTENDANCE AGENT

def create_attendance_agent(
    provider: str
):


    # Get selected AI provider

    llm = get_llm(
        provider
    )


    # Create LangChain Agent

    return create_agent(

        model=llm,

        tools=tools,

        system_prompt=SYSTEM_PROMPT

    )