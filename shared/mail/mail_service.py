from typing import List, Optional
import smtplib
from email.message import EmailMessage
import os
import json
import requests
from config.app import settings
from jinja2 import Environment, FileSystemLoader, select_autoescape, TemplateNotFound
from pathlib import Path


class MailService:
    """Simple mail service supporting SMTP and SendGrid fallback.

    Usage:
        svc = MailService()
        svc.send_email(to=["a@x.com"], subject="hi", html="<p>...</p>")
    """

    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.smtp_use_tls = settings.smtp_use_tls
        self.sendgrid_api_key = settings.sendgrid_api_key

    def _send_via_smtp(
        self,
        to: List[str],
        subject: str,
        plain: Optional[str] = None,
        html: Optional[str] = None,
        from_addr: Optional[str] = None,
    ) -> dict:
        msg = EmailMessage()
        from_addr = (
            from_addr
            or self.smtp_username
            or f"no-reply@{os.getenv('COOKIE_DOMAIN','localhost')}"
        )
        msg["From"] = from_addr
        msg["To"] = ", ".join(to)
        msg["Subject"] = subject
        if html and plain:
            msg.set_content(plain)
            msg.add_alternative(html, subtype="html")
        elif html:
            msg.add_alternative(html, subtype="html")
        else:
            msg.set_content(plain or "")

        try:
            if self.smtp_use_tls:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10)
                server.starttls()
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10)

            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)

            server.send_message(msg)
            server.quit()
            return {"ok": True, "provider": "smtp"}
        except Exception as e:
            return {"ok": False, "provider": "smtp", "error": str(e)}

    def _send_via_sendgrid(
        self,
        to: List[str],
        subject: str,
        plain: Optional[str] = None,
        html: Optional[str] = None,
        from_addr: Optional[str] = None,
    ) -> dict:
        if not self.sendgrid_api_key:
            return {"ok": False, "provider": "sendgrid", "error": "no_api_key"}

        url = "https://api.sendgrid.com/v3/mail/send"
        from_addr = (
            from_addr
            or self.smtp_username
            or f"no-reply@{os.getenv('COOKIE_DOMAIN','localhost')}"
        )
        content = []
        if plain:
            content.append({"type": "text/plain", "value": plain})
        if html:
            content.append({"type": "text/html", "value": html})
        if not content:
            content = [{"type": "text/plain", "value": ""}]

        payload = {
            "personalizations": [{"to": [{"email": t} for t in to]}],
            "from": {"email": from_addr},
            "subject": subject,
            "content": content,
        }

        try:
            r = requests.post(
                url,
                headers={
                    "Authorization": f"Bearer {self.sendgrid_api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps(payload),
                timeout=10,
            )
            if r.status_code in (200, 202):
                return {
                    "ok": True,
                    "provider": "sendgrid",
                    "status_code": r.status_code,
                }
            return {
                "ok": False,
                "provider": "sendgrid",
                "status_code": r.status_code,
                "body": r.text,
            }
        except Exception as e:
            return {"ok": False, "provider": "sendgrid", "error": str(e)}

    def send_email(
        self,
        to: List[str],
        subject: str,
        plain: Optional[str] = None,
        html: Optional[str] = None,
        from_addr: Optional[str] = None,
        prefer: Optional[str] = None,
    ) -> dict:
        """Send email. prefer can be 'smtp' or 'sendgrid'. If preferred provider fails, fallback to the other.
        Returns dict with result info.
        """
        # try preferred provider first
        providers = []
        if prefer == "sendgrid":
            providers = ["sendgrid", "smtp"]
        elif prefer == "smtp":
            providers = ["smtp", "sendgrid"]
        else:
            # prefer smtp by default
            providers = ["smtp", "sendgrid"]

        results = {}
        for p in providers:
            if p == "smtp":
                res = self._send_via_smtp(
                    to, subject, plain=plain, html=html, from_addr=from_addr
                )
            else:
                res = self._send_via_sendgrid(
                    to, subject, plain=plain, html=html, from_addr=from_addr
                )

            results[p] = res
            if res.get("ok"):
                return {"ok": True, "used": p, "result": res}

        # all failed
        return {"ok": False, "results": results}

    def send_template(
        self,
        template_name: str,
        to: List[str],
        subject: str,
        context: dict,
        from_addr: Optional[str] = None,
        prefer: Optional[str] = None,
    ) -> dict:
        """Render template from shared/templates and send.

        Template lookup:
          - shared/templates/{template_name}.html  -> used as html body
          - shared/templates/{template_name}.txt   -> used as plain text body (optional)

        Example: send_template('welcome', [...], 'Welcome', {'user': {...}})
        """
        # locate templates directory relative to project root
        templates_dir = Path(__file__).resolve().parents[1] / "templates"
        env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html", "xml"]),
        )

        html_body = None
        text_body = None
        # try html by reading file (and tolerate alternative comment syntax)
        html_path = templates_dir / f"{template_name}.html"
        if html_path.exists():
            try:
                raw = html_path.read_text(encoding="utf-8")
                # tolerate Django-style comments {% comment %}...{% endcomment %}
                raw = raw.replace("{% comment %}", "{#").replace("{% endcomment %}", "#}")
                tpl = env.from_string(raw)
                html_body = tpl.render(**context)
            except Exception:
                html_body = None
        else:
            html_body = None

        # try plain text
        txt_path = templates_dir / f"{template_name}.txt"
        if txt_path.exists():
            try:
                raw = txt_path.read_text(encoding="utf-8")
                raw = raw.replace("{% comment %}", "{#").replace("{% endcomment %}", "#}")
                tpl = env.from_string(raw)
                text_body = tpl.render(**context)
            except Exception:
                text_body = None
        else:
            text_body = None

        # if no bodies found, error
        if not html_body and not text_body:
            return {"ok": False, "error": "template_not_found"}

        return self.send_email(
            to=to,
            subject=subject,
            plain=text_body,
            html=html_body,
            from_addr=from_addr,
            prefer=prefer,
        )


mail_service = MailService()
