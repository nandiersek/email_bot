import os
import smtplib
from email.message import EmailMessage
from anthropic import Anthropic


def get_env(name):
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing environment variable: {name}")
    return value


def generate_email(client, sender_email, recipient_email, email_number):
    prompt = f"""
Write a short, natural email.

Context:
- Sender: {sender_email}
- Recipient: {recipient_email}
- This is email number {email_number} sent by this sender today.

Rules:
- Keep it under 100 words.
- Make it realistic and casual-professional.
- Do not mention AI.
- Do not include fake phone numbers, addresses, or links.
- Return exactly this format:

SUBJECT: ...
BODY: ...
"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=300,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    text = response.content[0].text.strip()

    subject = "Daily message"
    body = text

    if "SUBJECT:" in text and "BODY:" in text:
        subject = text.split("BODY:")[0].replace("SUBJECT:", "").strip()
        body = text.split("BODY:")[1].strip()

    return subject, body


def send_email(
    smtp_host,
    smtp_port,
    sender_email,
    sender_password,
    recipient_email,
    subject,
    body
):
    msg = EmailMessage()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(smtp_host, int(smtp_port)) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)


def main():
    client = Anthropic(api_key=get_env("CLAUDE_API_KEY"))

    smtp_host = get_env("SMTP_HOST")
    smtp_port = get_env("SMTP_PORT")

    accounts = [
        {
            "email": get_env("EMAIL_1_ADDRESS"),
            "password": get_env("EMAIL_1_PASSWORD"),
        },
        {
            "email": get_env("EMAIL_2_ADDRESS"),
            "password": get_env("EMAIL_2_PASSWORD"),
        },
        {
            "email": get_env("EMAIL_3_ADDRESS"),
            "password": get_env("EMAIL_3_PASSWORD"),
        },
    ]

    for sender_account in accounts:
        sender_email = sender_account["email"]
        sender_password = sender_account["password"]

        recipients = [
            account["email"]
            for account in accounts
            if account["email"] != sender_email
        ]

        for email_number, recipient_email in enumerate(recipients, start=1):
            subject, body = generate_email(
                client=client,
                sender_email=sender_email,
                recipient_email=recipient_email,
                email_number=email_number
            )

            send_email(
                smtp_host=smtp_host,
                smtp_port=smtp_port,
                sender_email=sender_email,
                sender_password=sender_password,
                recipient_email=recipient_email,
                subject=subject,
                body=body
            )

            print(f"Sent email {email_number} from {sender_email} to {recipient_email}")


if __name__ == "__main__":
    main()
