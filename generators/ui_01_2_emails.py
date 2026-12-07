"""Build the UI-01.2b email thread as .txt and .mbox."""
import mailbox
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email.utils import format_datetime
from pathlib import Path

OUT = Path(__file__).parent.parent / "assistant-tests/UI-01.2-unstructured-extraction/input"
P = {k: (n, f"{n.lower().replace(' ', '.').replace('é', 'e').replace('ï', 'i')}@dnis.example") for k, n in
     dict(R="Renée Castonguay", O="Omar Siddiqui", H="Hannah Lindqvist", B="Ben Atagotaaluk", S="Sunita Rao").items()}
ET = timezone(timedelta(hours=-4))
MSGS = [
 ("R", "2026-09-08 09:12", "Hi all,\n\nKicking this off so we have one thread. My proposal for the new employee portal: we launch on Monday, November 2, with a pilot group of 300 users before that. Shout if you disagree.\n\nRenée"),
 ("O", "2026-09-08 10:40", "Fine with me. For sign-in, we will support the authenticator app and text-message codes, so nobody gets stuck.\n\nOmar"),
 ("H", "2026-09-08 13:05", "Could we go earlier? Communications has a slot on October 26 and nothing in November. Let's say October 26.\n\nHannah"),
 ("B", "2026-09-09 08:31", "October 26 is too tight for training. If we really want that date, the pilot has to shrink to 50 users, that's all I can train by then.\n\nBen"),
 ("S", "2026-09-09 11:20", "Service desk here. We'll cover launch week with our normal hours, 8:00 to 16:00 ET. That's confirmed on my side.\n\nSunita"),
 ("H", "2026-09-09 11:52", "Normal hours won't work, the Yukon and BC offices start when you're half done. I told the regions they'd have 24-hour support in launch week.\n\nHannah"),
 ("R", "2026-09-10 09:03", "OK, stepping back. October 26 is off the table, Ben is right about training. November 2 collides with the pay system freeze, I'd missed that. So: November 9. Pilot size still to be settled.\n\nRenée"),
 ("O", "2026-09-10 15:47", "Update on sign-in. Security reviewed it and will not accept text-message codes. I've agreed with them: authenticator app only. This replaces what I wrote on the 8th. Already changed in the build.\n\nOmar"),
 ("B", "2026-09-11 10:15", "With the later date I can train 150 people. Renée and I just spoke and agreed: 150 users for the pilot, all from Finance and HR. Please ignore the 50 I mentioned before.\n\nBen"),
 ("S", "2026-09-14 09:26", "On hours: we can't staff 24 hours and Hannah has now corrected that with the regions. Director approved overtime for 7:00 to 19:00 ET in launch week. That is final, the shifts are posted.\n\nSunita"),
 ("R", "2026-09-15 14:02", "One more date change and then I'm locking it. November 9 is the week of Remembrance Day and half the regions are away on the 11th. We launch on Monday, November 16. The DG signed off an hour ago, so this one is final.\n\nRenée"),
 ("H", "2026-09-15 16:38", "November 16 works for communications, booking it now.\n\nOne leftover: the old portal's archive. I'd suggest we keep it for 90 days, but Omar thinks we need to keep it for longer for information management reasons. Let's pick that up at the next meeting rather than here.\n\nHannah"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mbox_path = OUT / "b-email-thread.mbox"
    mbox_path.unlink(missing_ok=True)
    box = mailbox.mbox(mbox_path)
    txt, prev = [], None
    for i, (who, when, body) in enumerate(MSGS, 1):
        dt = datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=ET)
        name, addr = P[who]
        m = EmailMessage()
        m["From"] = f"{name} <{addr}>"
        m["To"] = ", ".join(a for k, (_, a) in P.items() if k != who)
        m["Subject"] = ("" if i == 1 else "RE: ") + "Employee portal launch - dates and details"
        m["Date"] = format_datetime(dt)
        m["Message-ID"] = f"<portal-{i:02d}@dnis.example>"
        if prev:
            m["In-Reply-To"] = prev
        prev = m["Message-ID"]
        m.set_content(body)
        mm = mailbox.mboxMessage(m)
        mm.set_from("sender@dnis.example", dt.timetuple())
        box.add(mm)
        txt.append(f"From: {m['From']}\nSent: {dt:%A, %B %d, %Y %H:%M}\nTo: {m['To']}\nSubject: {m['Subject']}\n\n{body}\n")
    box.flush(); box.close()
    (OUT / "b-email-thread.txt").write_text(("\n" + "_" * 60 + "\n\n").join(txt), encoding="utf-8")


if __name__ == "__main__":
    main()
