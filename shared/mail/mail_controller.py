# Mail Controller
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from shared.mail.mail_service import MailService

router = APIRouter(prefix="/api/v1", tags=["mail"])
mail_service = MailService()


class MailRequest(BaseModel):
    template_name: str
    to: str
    subject: str
    context: dict


@router.post("/mail/welcome-email")
def send_welcome_email(mail_request: MailRequest):
    try:
        mail_request.template_name = (
            "welcome.html"  # Set the template name for welcome email
        )

        # check if request is valid
        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        # send email using mail service
        res = mail_service.send_template(
            to=mail_request.to,
            subject=mail_request.subject,
            template_name=mail_request.template_name,
            context=mail_request.context,
        )

        if not res:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Welcome email sent successfully",
            "mail_request": mail_request.dict(),
            "is_sent": True if res else False,
        }
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


# send email when user signs up
@router.post("/mail/registration-email")
async def send_registration_email(mail_request: MailRequest):
    # Implementation for sending registration email
    try:
        mail_request.template_name = (
            "registration.html"  # Set the template name for registration email
        )

        # check if request is valid
        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        # send email using mail service
        res = mail_service.send_template(
            to=mail_request.to,
            subject=mail_request.subject,
            template_name=mail_request.template_name,
            context=mail_request.context,
        )
        if not res:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Welcome email sent successfully",
            "mail_request": mail_request.dict(),
            "is_sent": True if res else False,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# send password reset email
@router.post("/mail/send-password-reset-email")
async def send_password_reset_email(mail_request: MailRequest):
    # Implementation for sending password reset email
    try:
        mail_request.template_name = (
            "password_reset.html"  # Set the template name for password reset email
        )

        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_template(
            to=mail_request.to,
            subject=mail_request.subject,
            template_name=mail_request.template_name,
            context=mail_request.context,
        )
        if not res:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Password reset email sent successfully",
            "mail_request": mail_request.dict(),
            "is_sent": True if res else False,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# send notification email
@router.post("/mail/send-notification-email")
async def send_notification_email(mail_request: MailRequest):
    # Implementation for sending notification email
    try:
        mail_request.template_name = (
            "notification.html"  # Set the template name for notification email
        )

        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_template(
            to=mail_request.to,
            subject=mail_request.subject,
            template_name=mail_request.template_name,
            context=mail_request.context,
        )
        if not res:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Notification email sent successfully",
            "mail_request": mail_request.dict(),
            "is_sent": True if res else False,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mail/approve-email")
def send_approval_email(mail_request: MailRequest):
    try:
        mail_request.template_name = (
            "approve.html"  # Set the template name for approval email
        )

        if not mail_request.to or not mail_request.subject:
            raise HTTPException(status_code=400, detail="Invalid mail request")

        res = mail_service.send_template(
            to=mail_request.to,
            subject=mail_request.subject,
            template_name=mail_request.template_name,
            context=mail_request.context,
        )
        if not res:
            raise HTTPException(status_code=500, detail="Failed to send email")

        return {
            "message": "Approval email sent successfully",
            "mail_request": mail_request.dict(),
            "is_sent": True if res else False,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
