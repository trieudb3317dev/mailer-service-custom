# Mail Controller
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from shared.mail.mail_service import MailService
import os
import sys

router = APIRouter(prefix="/api/v1", tags=["mail"])
mail_service = MailService()

# ensure project root is on sys.path so package-style imports work when running this script
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

mail_service = MailService()


class MailRequest(BaseModel):
    template_name: str
    to: str
    subject: str
    context: dict
    html: str = None

# send email with not user html template, just plain text (for testing)
@router.post("/mail/send-plain-email")
def send_plain_email(mail_request: MailRequest):
    try:
        if (
            not mail_request.to
            or not mail_request.subject
            or not mail_request.html
        ):
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_email(
            to=[mail_request.to],
            subject=mail_request.subject,
            plain=json.dumps(
                mail_request.context
            ),  # send context as plain text for testing
            html=mail_request.html,
        )
        if not res.get("ok"):
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to send email",
                    "result": res,
                },
            )

        return {
            "message": "Plain email sent successfully",
            "result": res,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mail/welcome-email")
def send_welcome_email(mail_request: MailRequest):
    try:
        mail_request.template_name = "welcome"

        # check if request is valid
        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        # send email using mail service
        res = mail_service.send_template(
            template_name=mail_request.template_name,
            to=[mail_request.to],
            subject=mail_request.subject,
            context=mail_request.context,
        )

        # MailService returns a dict like {"ok": True, "used": "smtp", ...}
        if not res.get("ok"):
            # include provider error details for easier debugging
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to send email",
                    "result": res,
                },
            )

        return {
            "message": "Welcome email sent successfully",
            "result": res,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


# send email when user signs up
@router.post("/mail/registration-email")
def send_registration_email(mail_request: MailRequest):
    # Implementation for sending registration email
    try:
        mail_request.template_name = "registration"
        # check if request is valid
        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        # send email using mail service
        res = mail_service.send_template(
            template_name=mail_request.template_name,
            to=[mail_request.to],
            subject=mail_request.subject,
            context=mail_request.context,
        )
        if not res.get("ok"):
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to send email",
                    "result": res,
                },
            )

        return {
            "message": "Registration email sent successfully",
            "result": res,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


# send password reset email
@router.post("/mail/send-password-reset-email")
def send_password_reset_email(mail_request: MailRequest):
    # Implementation for sending password reset email
    try:
        mail_request.template_name = "password_reset"

        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_template(
            template_name=mail_request.template_name,
            to=[mail_request.to],
            subject=mail_request.subject,
            context=mail_request.context,
        )
        if not res.get("ok"):
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to send email",
                    "result": res,
                },
            )

        return {
            "message": "Password reset email sent successfully",
            "result": res,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


# send notification email
# @router.post("/mail/send-notification-email")
# def send_notification_email(mail_request: MailRequest):
#     # Implementation for sending notification email
#     try:
#         mail_request.template_name = "notification"

#         if not mail_request.to or not mail_request.subject:
#             raise HTTPException(status_code=400, detail="Invalid mail request")

#         res = mail_service.send_template(
#             template_name=mail_request.template_name,
#             to=[mail_request.to],
#             subject=mail_request.subject,
#             context=mail_request.context,
#         )
#         if not res.get("ok"):
#             raise HTTPException(status_code=500, detail={
#                 "message": "Failed to send email",
#                 "result": res,
#             })

#         return {
#             "message": "Notification email sent successfully",
#             "result": res,
#         }
#     except Exception as e:
#         if isinstance(e, HTTPException):
#             raise e
#         raise HTTPException(status_code=500, detail=str(e))


@router.post("/mail/approve-email")
def send_approval_email(mail_request: MailRequest):
    try:
        mail_request.template_name = "approve"

        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_template(
            template_name=mail_request.template_name,
            to=[mail_request.to],
            subject=mail_request.subject,
            context=mail_request.context,
        )
        if not res.get("ok"):
            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Failed to send email",
                    "result": res,
                },
            )

        return {
            "message": "Approval email sent successfully",
            "result": res,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))
