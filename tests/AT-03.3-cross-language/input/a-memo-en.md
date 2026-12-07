# Memo: What we learned from the October storage outage

To: All technical staff
From: Ines Kowalczyk, Director, Platform Operations
Date: November 12, 2026

On October 21, our main storage cluster went down for 3 hours and 40 minutes. Eleven services were affected, and roughly 2,300 employees could not open shared files. No data was lost. This memo explains what went wrong, what went right, and what we are changing.

The short version is that we were bitten by a known issue. In August, the vendor warned that controllers running firmware 8.2 could restart if more than 85 percent of the cache was in use. We read the notice, opened a ticket, and put the upgrade on the back burner because the cluster rarely went above 60 percent. Then, on October 21, a reporting job that normally runs overnight kicked off at 10:15 in the morning. Cache use shot up to 91 percent, and the first controller restarted. The second controller picked up the slack for about six minutes before it fell over too.

A few things went well. The on-call engineer spotted the pattern quickly and stopped the reporting job within 20 minutes. The service desk posted a bilingual notice before the phones started ringing off the hook. Our nightly backups were current, so we had a safety net that, thankfully, we did not need.

Other things did not go well. Failover looked good on paper, but we had not tested it under load since 2024. Our runbook assumed that only one controller would fail at a time. And for the first hour, two teams were working on the same problem without knowing it, because each had opened its own incident channel.

Here is what is changing. First, we upgraded the firmware to version 8.4 on October 24. Second, heavy reporting jobs now have a hard limit and cannot start between 7:00 and 18:00. Third, we will run a failover test under real load every quarter, starting on January 20, 2027. Fourth, every major incident will have one channel and one incident lead, no exceptions.

We also need to talk about how we handle vendor notices. This one was not ignored out of carelessness. Someone made a reasonable call with the information at hand. The problem is that nobody looked at that call again when conditions changed. From now on, any vendor notice that we choose to defer will get a review date and an owner. If the date passes without a review, it will land on my desk.

I want to be clear that this is not about pointing fingers. The people involved did careful work under pressure, and several of them skipped lunch, dinner, or both. What let us down was a process with a blind spot, and that is on me to fix.

If you have questions, or if you know of another deferred notice that keeps you up at night, please reach out to me directly. I would much rather hear about it over coffee than at two in the morning.
