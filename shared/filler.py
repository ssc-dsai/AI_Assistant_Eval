"""Seeded, readable filler prose about fictional regional operations. Standard library only."""
import random

SITES = ("Iqaluit|Rankin Inlet|Inuvik|Whitehorse|Yellowknife|Happy Valley-Goose Bay|Churchill|Kuujjuaq|Hay River|"
         "Norman Wells|Cambridge Bay|Dawson|Fort Smith|Schefferville|Moosonee|Watson Lake").split("|")
TOPICS = {
    "facilities": [
        "The {site} facility reported {n} maintenance requests during the period, of which {pct} per cent were closed within the service standard.",
        "Heating plant inspections at {site} found {m} components near the end of their service life.",
        "Staff at {site} replaced {n} metres of insulated piping before the first freeze.",
        "The building condition index for {site} rose by {m} points after the roof repairs.",
        "Fuel deliveries to {site} arrived {m} days later than planned because of road conditions.",
        "A review of office space at {site} identified {n} workstations that are used less than one day per week.",
        "The {site} team tested the standby generator {m} times and recorded no failed starts.",
        "Snow clearing at {site} required {n} equipment hours, which is close to the five-year average.",
        "Contractors completed the accessibility upgrades at {site} with {m} minor deficiencies left to correct.",
    ],
    "network": [
        "Average circuit use at {site} reached {pct} per cent of capacity in the busiest hour.",
        "Technicians at {site} replaced {m} switches that no longer receive firmware updates.",
        "The {site} office experienced {m} unplanned interruptions, most of them shorter than {n} minutes.",
        "Monitoring probes at {site} now report every {m} minutes instead of every hour.",
        "The satellite terminal at {site} was realigned after {n} days of reduced signal quality.",
        "Cable records for {site} matched the physical layout in {pct} per cent of the sampled cases.",
        "Wireless coverage tests at {site} found weak signal in {m} meeting rooms.",
        "The project installed {n} new network ports at {site} without interrupting daytime service.",
    ],
    "procurement": [
        "The {site} region issued {n} purchase orders, {m} of which needed a second approval.",
        "Bidders asked {n} questions during the solicitation for services at {site}.",
        "Evaluators for the {site} contract finished their individual scoring in {m} days.",
        "Invoices from suppliers at {site} were paid within standard in {pct} per cent of cases.",
        "A sample of {n} files from {site} contained all the required justification documents.",
        "The standing offer for equipment rental at {site} was used {m} times.",
        "Local suppliers won {pct} per cent of the small contracts awarded by {site}.",
    ],
    "training": [
        "At {site}, {n} employees completed the winter travel safety course.",
        "Instructors visited {site} {m} times and delivered each session in both official languages.",
        "Course evaluations from {site} gave an average satisfaction rating of {pct} per cent.",
        "The {site} office paired {m} new employees with experienced mentors.",
        "Attendance at {site} was affected by weather on {m} of the scheduled days.",
        "Managers at {site} asked for shorter modules that staff can finish between field visits.",
        "The refresher course for {site} was redesigned after {n} participants gave written comments.",
    ],
    "environment": [
        "Water samples taken near {site} met the guideline in {pct} per cent of the tests.",
        "Permafrost sensors at {site} recorded movement of {m} millimetres over the season.",
        "The {site} team recycled {n} kilograms of electronic equipment.",
        "Field crews near {site} documented {m} sites where erosion needs to be watched.",
        "Community members in {site} took part in {m} meetings about the monitoring results.",
        "Shoreline surveys near {site} covered {n} kilometres before the ice returned.",
        "The spill response kit at {site} was inspected {m} times and restocked once.",
    ],
    "records": [
        "The {site} office reviewed {n} boxes of paper records and transferred {m} of them to the archive.",
        "File naming at {site} followed the departmental convention in {pct} per cent of the sampled folders.",
        "Employees at {site} closed {n} inactive shared folders.",
        "The records room at {site} was reorganized over {m} weeks.",
        "Search requests handled by {site} took an average of {m} days to complete.",
        "A quality check at {site} found {m} duplicate series in the file plan.",
        "Digitization at {site} reached {n} pages per day once the second scanner was installed.",
    ],
}
LINKS = ["", "", "", "", "In addition, ", "By comparison, ", "During the same period, ", "According to the regional report, "]


class Filler:
    """Seeded, readable filler prose about fictional regional operations."""

    def __init__(self, seed):
        self.r = random.Random(seed)

    def sentence(self, topic):
        r = self.r
        s = r.choice(TOPICS[topic]).format(site=r.choice(SITES), n=r.randint(21, 480), m=r.randint(2, 19), pct=r.randint(61, 98))
        link = r.choice(LINKS)
        if not link:
            return s
        proper = s.split(" ")[0] in {"Bidders"} or any(s.startswith(x) for x in SITES)
        return link + (s if proper else s[0].lower() + s[1:])

    def paragraph(self, topic=None, n=None):
        topic = topic or self.r.choice(list(TOPICS))
        return " ".join(self.sentence(topic) for _ in range(n or self.r.randint(4, 7)))

    def words(self, count, topic=None):
        out, total = [], 0
        while total < count:
            p = self.paragraph(topic)
            out.append(p)
            total += len(p.split())
        return "\n\n".join(out)
