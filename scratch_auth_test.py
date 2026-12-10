import smtplib

try:
    s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5)
    s.login("noreply.masscommunicationai@gmail.com", "iegq tdaa lkbo rdkt")
    print("Login successful for noreply.masscommunicationai")
except Exception as e:
    print("Error noreply.masscommunicationai:", type(e), e)

try:
    s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5)
    s.login("multicommunicationai@gmail.com", "iegq tdaa lkbo rdkt")
    print("Login successful for multicommunicationai")
except Exception as e:
    print("Error multicommunicationai:", type(e), e)

try:
    s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5)
    s.login("noreply.multicommunicationai@gmail.com", "iegq tdaa lkbo rdkt")
    print("Login successful for noreply.multicommunicationai")
except Exception as e:
    print("Error noreply.multicommunicationai:", type(e), e)
