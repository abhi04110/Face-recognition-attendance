from enum import Enum

from fastapi import (
    APIRouter,
    Depends,
    Form,
    HTTPException
)

from app.agent.agent import (
    create_attendance_agent
)

from app.database.models import User

from app.utils.auth import (
    require_admin
)


router = APIRouter(

    prefix="/agent",

    tags=["AI Agent"]

)


class Provider(
    str,
    Enum
):

    gemini = "gemini"

    groq = "groq"

    openrouter = "openrouter"


@router.post("/chat")
def chat_with_agent(

    message: str = Form(...),

    provider: Provider = Form(
        Provider.gemini
    ),

    current_user: User = Depends(
        require_admin
    )
):

    message = message.strip()


    if not message:

        raise HTTPException(

            status_code=400,

            detail="Message cannot be empty"

        )


    try:

        agent = create_attendance_agent(
            provider.value
        )


        result = agent.invoke(

            {

                "messages": [

                    {

                        "role": "user",

                        "content": message

                    }

                ]

            }

        )


    except HTTPException:

        raise


    except Exception as error:

        print(
            "Agent error:",
            repr(error)
        )


        raise HTTPException(

            status_code=500,

            detail="AI Agent failed"

        )


    final_message = result[
        "messages"
    ][-1]


    answer = final_message.content


    if isinstance(
        answer,
        list
    ):

        text_parts = []


        for item in answer:

            if isinstance(
                item,
                dict
            ):

                if "text" in item:

                    text_parts.append(
                        item["text"]
                    )

            else:

                text_parts.append(
                    str(item)
                )


        answer = "\n".join(
            text_parts
        )


    return {

        "provider": provider.value,

        "message": answer

    }