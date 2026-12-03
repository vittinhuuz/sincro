"""Envio de e-mail (usado na recuperação de senha).

No Render grátis as portas SMTP (25, 465, 587) são bloqueadas, então o caminho principal é a API HTTP da
Brevo (grátis; só precisa confirmar o e-mail remetente). O SMTP fica como alternativa para outras hospedagens.
Variáveis (.env): BREVO_API_KEY + EMAIL_REMETENTE   (ou SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_SENHA + EMAIL_REMETENTE)
"""
import os
import smtplib
from email.message import EmailMessage

import requests


def configurado():
    return bool(os.getenv("EMAIL_REMETENTE", "").strip() and (os.getenv("BREVO_API_KEY") or os.getenv("SMTP_HOST")))


def enviar_email(para, assunto, texto):
    remetente, nome = os.getenv("EMAIL_REMETENTE", "").strip(), os.getenv("EMAIL_NOME", "Sincro")
    if not configurado():
        raise RuntimeError("E-mail não configurado (defina EMAIL_REMETENTE e BREVO_API_KEY no .env).")
    if os.getenv("BREVO_API_KEY"):
        r = requests.post("https://api.brevo.com/v3/smtp/email", timeout=15,
                          headers={"api-key": os.getenv("BREVO_API_KEY"), "accept": "application/json"},
                          json={"sender": {"name": nome, "email": remetente}, "to": [{"email": para}],
                                "subject": assunto, "textContent": texto})
        if r.status_code >= 300:
            raise RuntimeError(f"Brevo recusou o envio (HTTP {r.status_code}): {r.text[:200]}")
        return
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = f"{nome} <{remetente}>", para, assunto
    msg.set_content(texto)
    host, porta = os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT", "587"))
    if porta == 465:
        with smtplib.SMTP_SSL(host, porta, timeout=15) as s:
            s.login(os.getenv("SMTP_USER", ""), os.getenv("SMTP_SENHA", ""))
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, porta, timeout=15) as s:
            s.starttls()
            s.login(os.getenv("SMTP_USER", ""), os.getenv("SMTP_SENHA", ""))
            s.send_message(msg)
