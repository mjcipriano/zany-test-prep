"""Hard-tier teaching screens for AP U.S. Government and Politics: how to apply a required case, document
or rule to a situation the student has not seen. The situations are invented and politically neutral. Every
case, date and holding is sourced in docs/fact-checks/v320-hl-social.md."""
from __future__ import annotations

from .hard_lessons import screen

HARD = {
    "gov_foundations": [
        screen(
            "Same question, opposite answers",
            "Federalist No. 10 and Brutus No. 1 both ask how large a republic can be, so a line about size fits either "
            "one until you see its verdict. Find what the writer fears. Madison fears a majority faction. Brutus fears "
            "rulers too far away to know the people.",
            ["Federalist No. 10: a large republic is safer, because no one faction easily takes over.",
             "Brutus No. 1: a large republic loses touch with the people and swallows the states.",
             "Federalist No. 51: the branches check each other. That is about structure, not size.",
             "Many groups compete: pluralist. Citizens take part directly: participatory. A few lead: elite."]),
        screen(
            "Worked example: whose voice is this?",
            "Written for this lesson: “A man who is sent to speak for a hundred thousand people will know few of them, "
            "and they will not know him. How can they trust laws made by a stranger?” Which foundational document "
            "makes this argument?",
            ["Topic: how large a district or a republic should be.",
             "Verdict: is size a danger here, or a protection?"],
            "1. Find the topic. The writer talks about size and representation.\n"
            "2. Find the verdict. Size is a problem: the people and their representative are strangers.\n"
            "3. Test Federalist No. 10. It also discusses size and representatives, so it tempts. But it says that a "
            "larger republic helps. Wrong verdict.\n"
            "4. Test Federalist No. 51. It is about branches checking each other. Wrong topic.\n"
            "5. Test Brutus No. 1. It warns that people in a large republic will not know or trust their rulers.\n"
            "6. Answer: Brutus No. 1."),
    ],
    "gov_federalism": [
        screen(
            "Start with the power, then the limit",
            "For any federal law in a question, ask first which listed power Congress is using. If it is using a means "
            "to carry out a listed power, think of McCulloch v. Maryland. If it is stretching the commerce clause to "
            "something that is not economic, think of United States v. Lopez.",
            ["McCulloch v. Maryland (1819): implied powers are allowed, and a state may not tax the national bank.",
             "United States v. Lopez (1995): having a gun near a school is not commerce, so the law fell.",
             "Block grant: broad purpose, more state choice. Categorical grant: narrow purpose, strict rules.",
             "Within its listed and implied powers, federal law is supreme over state law."]),
        screen(
            "Worked example: a snake near the playground",
            "Invented law: Congress makes it a crime to have a pet snake within 500 feet of a playground. Its reason: "
            "frightened families stay home and spend less money. A man who was walking with his snake is charged. "
            "Which required case helps him most?",
            ["The man was not buying, selling or shipping anything.",
             "Look for the chain of steps between the act and the economy."],
            "1. Which power is Congress using? The reason given is spending, so it is the commerce clause.\n"
            "2. Is the act itself economic? No. He only had the animal with him.\n"
            "3. The link to commerce is a chain of guesses: fear, then staying home, then less spending.\n"
            "4. That matches Lopez: having a gun near a school was held not to be commerce.\n"
            "5. Reject McCulloch. It approves means that carry out a listed power. Here the listed power is the "
            "thing in doubt.\n"
            "6. Answer: Lopez, which points toward striking the law down."),
    ],
    "gov_congress": [
        screen(
            "Two redistricting cases, two complaints",
            "Both required cases let voters challenge district lines in federal court. Ask what is wrong with the "
            "lines: the number of people in each district, or the use of race to draw them. Shaw still applies: in "
            "Louisiana v. Callais (2026) the Court struck down another map as drawn by race.",
            ["Baker v. Carr (1962): courts can hear a claim that districts have very unequal populations.",
             "Shaw v. Reno (1993): a district that only race can explain can be challenged under equal protection.",
             "Rules Committee and discharge petition: House. Filibuster and cloture: Senate.",
             "Delegate: votes as the voters wish. Trustee: votes by his or her own judgment."]),
        screen(
            "Worked example: a long, thin district",
            "Invented case: A state draws ten House districts with equal populations. One of them follows a highway for "
            "150 miles to join neighborhoods of one race in five cities, and the mapmakers say that race was their main "
            "guide. A voter sues and cites Baker v. Carr. Did she choose the right case?",
            ["Check the numbers first. Are the districts equal in population?",
             "Both cases rest on the equal protection clause, so the clause does not settle it."],
            "1. State the complaint: race was the main guide for the lines.\n"
            "2. Check Baker. It opened the courts to claims about unequal population. These ten districts are equal, "
            "so Baker's problem is not here.\n"
            "3. Check Shaw. It involved an oddly shaped district said to be drawn by race. That fits.\n"
            "4. Reject “courts cannot hear redistricting cases.” Baker ended that view for claims of this kind.\n"
            "5. Answer: no. Shaw v. Reno is the better case."),
    ],
    "gov_presidency": [
        screen(
            "Name the tool by who has to agree",
            "The president's tools look alike in a short scene because each ends with the president getting something "
            "done. Separate them by asking who else must agree, and who is being told what to do: Congress, another "
            "country, the public or the president's own agencies.",
            ["Orders to federal agencies: executive order. No vote is needed.",
             "Deal with a foreign leader, no Senate vote: executive agreement. Two-thirds of the Senate: treaty.",
             "Signs a bill but says how it will be read: signing statement.",
             "An agency fills in the details of a law: rule making, a power Congress gave it."]),
        screen(
            "Worked example: the bill left on the desk",
            "Invented case: Congress sends the president a bill on December 19 and adjourns for good on December 23. "
            "The president does not sign it and does not send it back. The ten days for review end with Congress gone. "
            "What happens to the bill?",
            ["Silence can mean two opposite things. The deciding fact is where Congress is.",
             "Sundays do not count in the ten days."],
            "1. The president has ten days, not counting Sundays, to sign or return a bill.\n"
            "2. Did the president act? No. So look at Congress when the time ran out.\n"
            "3. If Congress had stayed in session, the bill would now be law without a signature. That is the "
            "tempting answer.\n"
            "4. Congress had adjourned, so the bill could not be returned. It does not become law: a pocket veto.\n"
            "5. Reject “Congress can override by two-thirds.” Nothing was returned to vote on.\n"
            "6. Answer: the bill is dead. Congress would have to pass it again."),
    ],
    "gov_judiciary": [
        screen(
            "What can undo a Supreme Court ruling?",
            "Hard questions ask how the other branches can answer the Court. It depends on what the Court read. If it "
            "read an ordinary law, Congress can rewrite the law. If it read the Constitution, a new law is not enough. "
            "For activism and restraint, ask whether the judges set aside the elected branches.",
            ["Marbury v. Madison (1803): courts may strike down laws that conflict with the Constitution.",
             "Federalist No. 78: judges have neither force nor money, only judgment, so they need life tenure.",
             "Activism and restraint describe the judge's role. Either can lead to a liberal or conservative result.",
             "Precedent is the earlier ruling. Stare decisis is the habit of following it."]),
        screen(
            "Worked example: Congress dislikes a ruling",
            "Invented case: By 5 to 4, the Supreme Court rules that the words “rail station” in a federal safety law do "
            "not include freight yards. Most members of Congress wanted freight yards covered. What is the simplest "
            "way for Congress to get its result?",
            ["Did the Court say that the law is unconstitutional, or only what its words mean?",
             "A 5 to 4 vote binds lower courts as much as 9 to 0."],
            "1. What did the Court read? The words of a law, not the Constitution.\n"
            "2. So the Court has not said that Congress lacks the power. It has said what the law now covers.\n"
            "3. Congress can pass a new law that says “rail stations and freight yards.”\n"
            "4. Reject “amend the Constitution.” That is the route when the ruling rests on the Constitution.\n"
            "5. Reject “override the Court by two-thirds.” Overrides are for vetoes, not rulings.\n"
            "6. Answer: rewrite the law by the ordinary process."),
    ],
    "gov_liberties": [
        screen(
            "Facts first, then the clause, then the case",
            "To apply a required case to a new story, ask three things. Is government the one acting? Which protection "
            "does the story touch? Which case turned on the same kind of facts? A shared topic, such as a school, is "
            "not enough: three of these cases happened in or about schools.",
            ["School leads prayer: Engel v. Vitale (1962). Law burdens a faith: Wisconsin v. Yoder (1972).",
             "Student protest: Tinker v. Des Moines (1969). Danger from speech: Schenck v. United States (1919).",
             "Stopping the press before it prints: New York Times Co. v. United States (1971).",
             "A right applied to the states: Gideon v. Wainwright (1963), McDonald v. Chicago (2010)."]),
        screen(
            "Worked example: the black buttons",
            "Invented case: At a public high school, thirty students wear plain black buttons to protest a new city "
            "curfew. Classes go on as usual. The principal orders the buttons off because they “might upset people.” "
            "Which required case applies, and who is likely to win?",
            ["Government is acting: a public school principal.",
             "Read for disruption. Did anything actually happen?"],
            "1. The buttons carry a message without words. That is symbolic speech.\n"
            "2. Which case has the same facts? In Tinker, students wore armbands to protest a war.\n"
            "3. Take its test: did the expression cause substantial disruption?\n"
            "4. Apply it. Classes went on as usual. A worry that people might be upset is not disruption.\n"
            "5. Reject Schenck. It upheld jailing people who urged men to dodge the wartime draft. No one here urges "
            "anyone to break a law.\n"
            "6. Answer: Tinker, and the students are likely to win."),
    ],
    "gov_rights": [
        screen(
            "Who did it: a state or a business?",
            "Civil rights questions often hide the deciding fact in the first few words: who is treating people "
            "unequally. The equal protection clause limits states. Reaching a private restaurant or employer took a "
            "law passed by Congress. Then ask where it happened: a school, a job, a hotel or a polling place.",
            ["Brown v. Board of Education (1954): segregated public schools violate equal protection.",
             "Civil Rights Act, 1964: public places, jobs. Voting Rights Act, 1965: elections. The Court narrowed it in 2013, and again in 2026.",
             "Title IX (1972): sex discrimination in education programs that take federal money.",
             "Required by law: de jure. Results from housing and choices: de facto."]),
        screen(
            "Worked example: turned away at the door",
            "Invented case: A privately owned hotel refuses to rent rooms to people of one religion. A student writes, "
            "“This violates the equal protection clause, so the guests can use Brown v. Board of Education.” What is "
            "wrong with the student's reasoning, and what should replace it?",
            ["Who refused the guests? Not a state and not a public school.",
             "Which law lists hotels and religion?"],
            "1. Who acted? A private business.\n"
            "2. The Fourteenth Amendment says that no state may deny equal protection. A hotel owner is not a state.\n"
            "3. Brown applied that clause to public schools, which states run. Its facts do not match.\n"
            "4. Which law reaches private hotels? The Civil Rights Act of 1964. It bars discrimination by race, "
            "color, religion or national origin in public accommodations.\n"
            "5. Reject Title IX. It covers sex discrimination in education.\n"
            "6. Answer: use the Civil Rights Act of 1964."),
    ],
    "gov_ideology": [
        screen(
            "Two questions sort most ideologies",
            "Ask what role a person wants government to have in the economy, then in personal and moral choices. One "
            "answer alone leaves two ideologies standing. For policy, ask who acts: Congress and the president use taxes "
            "and spending, while the Federal Reserve works on money and interest rates.",
            ["Libertarian: less government in both. A conservative agrees on the economy but may differ on the rest.",
             "Fiscal policy: taxes and spending. Monetary policy: the money supply and interest rates.",
             "Keynesian: raise demand in a downturn. Supply-side: cut taxes so that firms produce more.",
             "A poll is only as good as its sample. Size does not fix people who chose themselves."]),
        screen(
            "Worked example: a big poll and a small one",
            "Invented data: A TV show asks viewers to vote online on a new tax. 40,000 reply, and 71% oppose it. A firm "
            "polls a random sample of 1,000 adults. In that poll 52% oppose the tax, with a margin of ±3 points. What "
            "can you say about all adults?",
            ["Who had a chance to be asked in each poll?",
             "Turn the margin into a range before you use the word “majority.”"],
            "1. The online poll reached people who watch the show and cared enough to vote. They chose themselves.\n"
            "2. Its 40,000 replies do not fix that. Set it aside.\n"
            "3. The random sample gave every adult a chance, so it can speak for adults.\n"
            "4. Build the range: 52 − 3 = 49 and 52 + 3 = 55.\n"
            "5. Reject “a majority opposes the tax.” The range includes 49%, which is less than half.\n"
            "6. Answer: about half oppose it, somewhere near 49% to 55%. The poll does not settle whether that is a "
            "majority."),
    ],
    "gov_participation": [
        screen(
            "Look back, look ahead, or look at yourself",
            "The four voting models differ in what the voter weighs. The same candidate can win votes for all four "
            "reasons, so the candidate is not the clue. For the amendments, match the barrier that was removed, and "
            "remember that turnout is a rate, not a count.",
            ["Record in office: retrospective. Promises and plans: prospective.",
             "What helps me: rational choice. My party for every office: straight ticket.",
             "Amendments: race, 15th. Sex, 19th. Poll tax in federal elections, 24th. Age 18, 26th.",
             "Votes cast = eligible voters × turnout. A low rate in a big group can still be many votes."]),
        screen(
            "Worked example: check the headline",
            "Invented data: In one county, 20,000 people aged 18 to 29 are eligible and 30% of them vote. There are "
            "12,000 eligible people aged 65 and over, and 65% of them vote. A headline says, “Older people cast more "
            "than twice as many votes as the young.” Is it right?",
            ["The headline is about votes, so percents alone cannot answer it.",
             "Find where “twice” came from."],
            "1. Votes by the young: 20,000 × 0.30 = 6,000.\n"
            "2. Votes by the old: 12,000 × 0.65 = 7,800.\n"
            "3. Compare: 7,800 ÷ 6,000 = 1.3. The older group cast 1.3 times as many votes.\n"
            "4. Find the slip. 65% is more than twice 30%, so the writer compared rates and called them votes.\n"
            "5. Reject “the young cast more, because there are more of them.” Their group is larger, but not by "
            "enough.\n"
            "6. Answer: no. Turnout is more than double. Votes are not."),
    ],
    "gov_elections": [
        screen(
            "Follow the money to where it stops",
            "Questions on campaign money turn on one word: coordinate. What an outside group gives to a candidate, or spends together with the campaign, is limited. What it spends on its own is protected as speech. So ask who gets the money and whether the campaign helped to plan the spending.",
            ["PAC: gives limited amounts to candidates. Super PAC: spends without limit, but on its own.",
             "Citizens United v. FEC (2010): independent spending by corporations and unions is protected speech.",
             "Free rider: enjoys what a group won without joining it.",
             "Winner-take-all: in most states even a small lead brings every elector, so close states get attention."]),
        screen(
            "Worked example: three plans for $3 million",
            "Invented case: A company wants to spend $3 million to help Senator Lee win. Plan 1: give it all to her "
            "campaign. Plan 2: run its own ads after planning them with her staff. Plan 3: run its own ads with no "
            "contact with her campaign. Which plan does Citizens United protect?",
            ["What did the case protect: gifts to candidates, or independent spending?",
             "Paying for the ads yourself does not make them independent."],
            "1. State the ruling. It protects independent political spending by corporations and unions.\n"
            "2. Plan 1 is a gift to a candidate, not independent spending. The ruling did not free it from limits.\n"
            "3. Plan 2 looks independent because the company pays for the ads. But planning them with her staff is "
            "coordination.\n"
            "4. Plan 3 has no contact with the campaign. It is independent.\n"
            "5. Reject the common version, “companies may now give candidates unlimited money.” The case did not say "
            "that.\n"
            "6. Answer: Plan 3 only."),
    ],
}
