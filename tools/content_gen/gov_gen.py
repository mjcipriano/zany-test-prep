"""Concept tables for AP U.S. Government and Politics."""
from __future__ import annotations

from .ap_core import table_of
from .concept_gen import topic


# Pairs of concepts too close to be offered against each other (one is a kind
# of the other, or a situation showing one fairly shows both).
OVERLAPS = {
    "gov_foundations": ("popular sovereignty ~ participatory democracy, republicanism, social contract, Gettysburg Address, Declaration of Independence; "
                        "natural rights ~ Declaration of Independence, limited government; pluralist democracy ~ Federalist No. 10; social contract ~ Declaration of Independence; "
                        "Declaration of Independence ~ Gettysburg Address; republicanism ~ Gettysburg Address"),
    "gov_federalism": ("federalism ~ concurrent powers, reserved powers, enumerated powers; "
                       "McCulloch v. Maryland ~ necessary and proper clause, supremacy clause; "
                       "commerce clause ~ United States v. Lopez, enumerated powers; federalism ~ Federalist No. 39"),
    "gov_congress": "oversight ~ power of the purse, standing committee; standing committee ~ House Rules Committee",
    "gov_presidency": "veto ~ pocket veto; rule making ~ bureaucratic discretion",
    "gov_judiciary": ("judicial review ~ Marbury v. Madison, judicial activism; stare decisis ~ precedent, judicial restraint; "
                      "life tenure ~ Federalist No. 78; appellate jurisdiction ~ writ of certiorari"),
    "gov_liberties": ("establishment clause ~ Engel v. Vitale; free exercise clause ~ Wisconsin v. Yoder; "
                      "symbolic speech ~ Tinker v. Des Moines; prior restraint ~ New York Times Co. v. United States; "
                      "selective incorporation ~ Gideon v. Wainwright, McDonald v. Chicago"),
    "gov_rights": ("equal protection clause ~ Brown v. Board of Education, de jure segregation; "
                   "de jure segregation ~ Brown v. Board of Education; civil disobedience ~ Letter from Birmingham Jail"),
    "gov_ideology": ("fiscal policy ~ Keynesian economics, supply-side economics; "
                     "conservative ideology ~ supply-side economics; liberal ideology ~ Keynesian economics; "
                     "free enterprise ~ The Wealth of Nations, libertarian ideology, conservative ideology, supply-side economics; "
                     "The Wealth of Nations ~ libertarian ideology"),
    "gov_participation": "linkage institution ~ political party; rational-choice voting ~ prospective voting",
    "gov_elections": "Electoral College ~ winner-take-all; super PAC ~ Citizens United v. FEC",
}


def _t(skill, title, intro, block):
    return topic(skill, title, intro, block, prefix="gv_" + skill.split("_", 1)[1][:6], tags=["us_government"],
                 overlap=OVERLAPS.get(skill, ""))


TOPICS = [
    # ---- Unit 1: Foundations of American Democracy ------------------------------------------------
    _t("gov_foundations", "Ideals & Models of Democracy",
       "American government rests on a few ideas about where power comes from and how it should be limited. The "
       "founders disagreed about how much power a national government could safely hold.", """
natural rights | rights that people have simply by being human, which government does not grant and may not take away | The Declaration of Independence speaks of rights to life, liberty and the pursuit of happiness. | A writer argues that freedom of conscience exists before any government does. | ideals
popular sovereignty | the principle that government's authority comes from the people | The Constitution opens with the words "We the People." | Citizens approve a new state constitution by voting on it. | ideals
social contract | the idea that people agree to form a government and obey it in exchange for protection of their rights | A philosopher argues that people give up some freedom so that government can secure the rest. | Colonists claim the right to replace a government that has broken its agreement with them. | ideals
limited government | the principle that government may do only what the people have given it the power to do | A court strikes down a law because the Constitution gives Congress no authority to pass it. | A bill of rights lists things the government may never do. | ideals
republicanism | the principle that the people govern through representatives they elect | Voters choose members of Congress to make laws for them. | The founders rejected direct rule by the people in favor of elected lawmakers. | ideals
participatory democracy | a model of democracy that stresses broad, direct involvement of citizens in politics | Residents of a town meet to debate and vote on the local budget themselves. | A state lets voters pass laws directly by ballot initiative. | models
pluralist democracy | a model of democracy in which many organized groups compete to influence policy | Environmental groups, unions and business associations all lobby over a clean-air bill. | No single interest prevails; policy emerges from bargaining among many groups. | models
elite democracy | a model of democracy in which a small number of well-educated or wealthy people influence decisions | The Electoral College was designed so that chosen electors, not the public directly, would select the president. | A handful of major donors shapes which candidates can run serious campaigns. | models
Federalist No. 10 | the essay arguing that a large republic controls the dangers of faction better than a small one | Madison contends that so many competing interests in a big country keep any one from dominating. | An essay claims that extending the sphere of government makes majority tyranny less likely. | documents
Brutus No. 1 | the Anti-Federalist essay arguing that a large national government would threaten liberty and the states | An essay warns that the necessary and proper clause and supremacy clause will swallow the state governments. | A writer insists that a free republic can survive only in a small territory. | documents
Federalist No. 51 | the essay arguing that separation of powers and checks and balances keep government from abusing power | Madison writes that "ambition must be made to counteract ambition." | An essay explains that each branch must be given the means to resist the others. | documents
Articles of Confederation | the first national framework, which created a weak central government with no power to tax | Congress could ask the states for money but could not make them pay. | The national government had no executive and no national courts. | documents
Declaration of Independence | the 1776 document that justified independence by appeal to natural rights and the consent of the governed | A document holds that governments derive "their just powers from the consent of the governed." | A text lists a king's abuses and asserts a people's right to alter or abolish a government that destroys their rights. | documents
Gettysburg Address | Lincoln's 1863 speech that restated equality and government by the people as the nation's founding ideals | At a battlefield cemetery, a president says the nation was "dedicated to the proposition that all men are created equal." | A wartime speech resolves that "government of the people, by the people, for the people, shall not perish from the earth." | documents
"""),
    _t("gov_federalism", "The Constitution & Federalism",
       "The Constitution divides power among three branches and between the national government and the states. Where "
       "that second line falls has been argued over ever since.", """
separation of powers | the division of government into legislative, executive and judicial branches with distinct roles | Congress writes a law, the president carries it out and the courts interpret it. | The Constitution places lawmaking, enforcement and judging in three different institutions. | structure
checks and balances | the power of each branch to limit the actions of the others | The president vetoes a bill, and Congress overrides the veto. | The Senate refuses to confirm a president's nominee to the Supreme Court. | structure
federalism | the division of power between a national government and state governments | States issue driver's licenses while the national government coins money. | Both Washington and the state capitals may tax the same citizen. | structure
enumerated powers | powers of the national government that are listed in the Constitution | Congress declares war and regulates interstate commerce. | Article I gives Congress the power to coin money. | powers
reserved powers | powers kept by the states under the Tenth Amendment | States set the requirements for marriage licenses and run public schools. | A state decides how its local governments are organized. | powers
concurrent powers | powers shared by the national and state governments | Both levels of government collect taxes. | Both the nation and the states build roads and run courts. | powers
necessary and proper clause | the clause that lets Congress pass laws needed to carry out its listed powers | Congress charters a national bank although the Constitution does not mention one. | Congress creates an agency to help it collect taxes. | clauses
supremacy clause | the clause that makes the Constitution and federal law superior to state law | A state law that conflicts with a federal statute is struck down. | A state may not tax a legitimate federal institution out of existence. | clauses
commerce clause | the clause that gives Congress power to regulate trade among the states | Congress sets rules for goods shipped across state lines. | A federal law governs trucking companies that operate in several states. | clauses
categorical grant | federal money given to states for a specific purpose, with conditions attached | Washington gives a state funds that may be spent only on highway repair. | A state must meet federal standards to receive money for school lunches. | grants
block grant | federal money given to states for a broad purpose, with few conditions | A state receives a sum for "community development" and decides the details itself. | Funds for social services arrive with wide freedom in how to spend them. | grants
unfunded mandate | a federal requirement that states must follow without receiving money to pay for it | Washington orders states to make public buildings accessible but provides no funds. | A federal law requires costly new testing by states at their own expense. | grants
McCulloch v. Maryland | the decision that upheld implied powers and barred states from taxing the national government | The Court ruled that Congress could create a national bank and that a state could not tax it. | A ruling held that the necessary and proper clause gives Congress powers beyond those listed. | cases
United States v. Lopez | the decision that limited Congress's commerce power by striking down a federal ban on guns near schools | The Court held that carrying a gun in a school zone is not economic activity Congress may regulate. | A ruling marked the first limit on the commerce clause in decades, favoring the states. | cases
Federalist No. 39 | the essay arguing that the Constitution sets up a republic that is partly national and partly federal | Madison calls the proposed government "neither a national nor a federal Constitution, but a composition of both." | An essay notes that the House would draw its power from the people and the Senate from the states as equals. | structure
"""),
    # ---- Unit 2: Interactions Among Branches -------------------------------------------------------
    _t("gov_congress", "Congress",
       "Congress makes law through two chambers with different rules. The House is run by its majority; the Senate "
       "gives individual members far more power to delay.", """
filibuster | a tactic in the Senate of extended debate used to delay or block a vote | A senator speaks for hours to prevent a bill from coming to a vote. | A minority of senators refuses to end debate on an immigration bill. | senate
cloture | a vote, requiring 60 senators, to end debate on a bill | Supporters of a bill gather three-fifths of the Senate to cut off a filibuster. | Senators vote 63 to 37 to limit further debate on a bill and move toward a final vote. | senate
standing committee | a permanent committee that considers bills in a particular policy area | The House Agriculture Committee holds hearings on a farm bill. | A bill on banking is sent first to the panel that always handles financial matters. | organization
conference committee | a temporary committee of members of both chambers that resolves differences between their versions of a bill | Senators and representatives meet to merge two versions of a budget bill. | A compromise text is written after the House and Senate pass different bills. | organization
House Rules Committee | the committee that sets the terms of debate for bills on the House floor | A panel decides that a bill may be debated for one hour with no amendments. | Leaders use a committee to control which amendments members may offer. | organization
discharge petition | a petition signed by a majority of House members to force a bill out of committee | Members gather 218 signatures to bring a stalled bill to the floor. | Representatives bypass a committee chair who refuses to act on a bill. | organization
pork-barrel legislation | spending that benefits a specific district, used to win support for its representative | A member secures federal money for a bridge in her district. | A spending bill includes funds for a museum in a key lawmaker's hometown. | behavior
logrolling | trading votes among legislators | One member backs another's farm bill in exchange for support of his defense bill. | Two senators agree to vote for each other's amendments. | behavior
trustee model | the view that a representative should use his or her own judgment, even against constituents' wishes | A senator votes for a treaty she believes is right although most of her voters oppose it. | A member says he was elected to exercise his conscience, not to follow polls. | behavior
delegate model | the view that a representative should vote the way constituents want | A member opposes a bill he personally favors because his district is against it. | A representative polls her voters and votes accordingly. | behavior
oversight | congressional review of how the executive branch carries out the law | A committee calls an agency head to testify about wasted funds. | Lawmakers investigate how a department handled a disaster. | powers
power of the purse | Congress's authority to tax and to decide how money is spent | Congress refuses to fund a program the president wants. | Lawmakers cut an agency's budget to change its behavior. | powers
Baker v. Carr | the decision that let federal courts hear challenges to legislative districts, leading to "one person, one vote" | The Court ruled that unequal district populations could be challenged in federal court. | A ruling opened the way for districts of roughly equal population. | cases
Shaw v. Reno | the decision that districts drawn mainly on the basis of race may violate the equal protection clause | The Court questioned a bizarrely shaped district drawn to group voters by race. | A ruling held that racial gerrymanders must meet strict scrutiny. | cases
"""),
    _t("gov_presidency", "The Presidency & the Bureaucracy",
       "Presidents have a few formal powers and a growing set of informal ones. The bureaucracy turns laws into "
       "detailed rules and carries them out.", """
veto | the president's formal rejection of a bill, which Congress can override with a two-thirds vote in each chamber | The president returns a bill to Congress with a statement of objections. | Congress needs two-thirds of both houses to pass a bill the president has rejected. | formal
pocket veto | the president's rejection of a bill by leaving it unsigned when Congress adjourns within ten days | Congress adjourns, the president takes no action on a bill, and it dies. | A bill fails without a signature or a veto message because lawmakers have gone home. | formal
executive order | a presidential directive to the executive branch that has the force of law | The president orders federal agencies to change their hiring practices. | A president directs the military to desegregate without waiting for Congress. | informal
executive agreement | an agreement between the president and another country's leader that does not need Senate approval | The president settles a trade matter with a foreign leader without submitting a treaty. | A president commits to an arms arrangement that the Senate never votes on. | informal
signing statement | a president's written comment on a bill at the time of signing, often saying how it will be interpreted | On signing a law, the president announces that one section will be treated as advisory. | A president signs a bill but declares part of it unconstitutional. | informal
bully pulpit | the president's use of public attention to promote an agenda | The president gives a televised speech urging voters to pressure Congress. | A president tours the country to build support for a bill. | informal
Federalist No. 70 | the essay arguing for a single, energetic executive | Hamilton claims that one president can act with decision and be held responsible. | An essay argues that a plural executive would hide faults and slow action. | documents
War Powers Resolution | the 1973 law requiring the president to notify Congress of military action and limiting its length without approval | A president must report to Congress within 48 hours of sending troops into hostilities. | A law tries to reclaim Congress's role in decisions to use force. | formal
rule making | the process by which agencies write detailed regulations that carry out a law | An agency sets the exact amount of a pollutant that factories may release. | After Congress passes a broad safety law, a department writes the specific standards. | bureaucracy
bureaucratic discretion | the freedom of agencies to decide how to carry out the laws they administer | An agency chooses which violations to investigate first. | Officials decide how strictly to enforce a vaguely worded statute. | bureaucracy
iron triangle | the close, mutually helpful relationship among an agency, a congressional committee and an interest group | Farm groups, the agriculture committees and the Agriculture Department cooperate on subsidies. | A defense contractor, a military agency and an armed services committee support one another. | bureaucracy
merit system | hiring and promoting government workers on the basis of ability, not political loyalty | Applicants for federal jobs take competitive examinations. | A civil servant keeps her post when a new party takes office. | bureaucracy
"""),
    _t("gov_judiciary", "The Judiciary",
       "Federal judges serve for life and decide cases, yet their rulings shape policy. The courts' power rests on "
       "the willingness of others to accept and enforce their decisions.", """
judicial review | the power of courts to declare laws and executive actions unconstitutional | The Supreme Court strikes down a federal statute as contrary to the Constitution. | A court rules that a president's order exceeds his constitutional authority. | power
Marbury v. Madison | the 1803 decision that established judicial review | The Court declared part of an act of Congress unconstitutional for the first time. | Chief Justice Marshall wrote that it is the duty of the judiciary to say what the law is. | cases
Federalist No. 78 | the essay arguing that the judiciary is the least dangerous branch and that judges need life tenure to be independent | Hamilton writes that courts have neither the sword nor the purse, only judgment. | An essay defends permanent tenure for judges as protection for the Constitution. | documents
stare decisis | the practice of deciding cases according to earlier rulings | A court follows a decision made fifty years ago in a similar case. | Judges decline to overturn a long-settled rule. | practice
precedent | an earlier ruling that guides the decision of later, similar cases | Lawyers cite a past Supreme Court decision to support their argument. | A lower court is bound by what the high court has already decided. | practice
judicial activism | the view that courts should be willing to overturn precedents and strike down acts of the elected branches | A court sets aside its own older ruling and strikes down a law that passed by a wide margin. | Judges set aside the decision of an elected legislature on constitutional grounds. | philosophy
judicial restraint | the view that courts should follow precedent, defer to the elected branches and overturn laws only when clearly necessary | A justice votes to uphold a law she dislikes because the legislature had the power to pass it. | Judges say that policy changes should come from lawmakers, not courts. | philosophy
original jurisdiction | the authority of a court to hear a case first | A dispute between two states goes directly to the Supreme Court. | A federal district court holds the trial in a new case. | jurisdiction
appellate jurisdiction | the authority of a court to review decisions of lower courts | The Supreme Court reviews a ruling by a federal court of appeals. | A higher court examines whether a trial court applied the law correctly. | jurisdiction
writ of certiorari | an order by which the Supreme Court agrees to hear a case from a lower court | Four justices vote to review a lower court's ruling. | The Court calls up the record of a case it has chosen to decide. | jurisdiction
life tenure | the provision that federal judges hold office during good behavior | A justice appointed decades ago continues to serve long after the president who chose her has left. | Judges cannot be removed for unpopular rulings. | power
majority opinion | the written explanation of a court's decision, joined by most of the judges | Five justices sign one statement that explains why their side won the case. | The winning side's rationale is published as the ruling of the Court. | practice
"""),
    # ---- Unit 3: Civil Liberties and Civil Rights ------------------------------------------------
    _t("gov_liberties", "Civil Liberties",
       "Civil liberties are protections against government. Most now apply to the states as well as the national "
       "government, case by case.", """
establishment clause | the First Amendment clause that bars government from setting up or favoring a religion | A court forbids a public school from composing an official prayer. | A city may not fund one church's religious services. | religion
free exercise clause | the First Amendment clause that protects people's right to practice their religion | A court exempts Amish families from a compulsory schooling law past eighth grade. | A state may not punish people simply for holding a religious belief. | religion
Engel v. Vitale | the decision that school-sponsored prayer in public schools violates the establishment clause | The Court struck down a state-written prayer recited in classrooms. | A ruling held that even a voluntary, nondenominational school prayer is unconstitutional. | cases
Wisconsin v. Yoder | the decision that requiring Amish students to attend school past eighth grade violated the free exercise clause | The Court sided with parents whose faith conflicted with a compulsory attendance law. | A ruling put religious practice ahead of a state's interest in two more years of schooling. | cases
symbolic speech | nonverbal conduct that expresses an idea and is protected by the First Amendment | Students wear black armbands to protest a war. | A protester burns a flag at a demonstration. | speech
Tinker v. Des Moines | the decision that students keep their free speech rights at school unless their expression causes substantial disruption | The Court protected students who wore armbands to protest the Vietnam War. | A ruling held that students do not shed their rights at the schoolhouse gate. | cases
prior restraint | government action that blocks expression before it is published | Officials seek a court order to stop a newspaper from printing a story. | A censor must approve articles before they can appear. | speech
New York Times Co. v. United States | the decision that the government could not block publication of the Pentagon Papers | The Court rejected an attempt to stop newspapers from printing classified documents about the Vietnam War. | A ruling set a very heavy burden for any prior restraint on the press. | cases
Schenck v. United States | the decision that speech creating a clear and present danger is not protected | The Court upheld the conviction of a man who urged resistance to the military draft in wartime. | A ruling held that the First Amendment does not protect words that pose an immediate threat. | cases
selective incorporation | the process by which the Supreme Court has applied most of the Bill of Rights to the states through the Fourteenth Amendment | A ruling holds that a state, not only the national government, must respect the right to counsel. | Case by case, protections that once bound only Congress come to bind state governments. | process
exclusionary rule | the rule that evidence obtained illegally may not be used at trial | A judge throws out drugs found in a search conducted without a warrant. | Prosecutors lose their case because police seized the key evidence unlawfully. | process
Gideon v. Wainwright | the decision that states must provide a lawyer to defendants who cannot afford one in felony cases | The Court ruled for a man forced to defend himself at trial because he was poor. | A ruling applied the Sixth Amendment right to counsel to the states. | cases
McDonald v. Chicago | the decision that the Second Amendment right to keep and bear arms applies to the states | The Court sided with residents who had challenged their city's handgun ban. | A ruling incorporated the right to bear arms through the Fourteenth Amendment. | cases
"""),
    _t("gov_rights", "Civil Rights",
       "Civil rights are guarantees of equal treatment. They have been won through amendments, court decisions, "
       "legislation and the pressure of social movements.", """
equal protection clause | the Fourteenth Amendment clause that requires states to treat people equally under the law | A court strikes down a state law that assigns children to schools by race. | A challenge argues that a state treats two groups of citizens differently without good reason. | constitution
due process clause | the clause that bars government from taking life, liberty or property without fair procedures | A state must hold a hearing before taking away a person's property. | A conviction is overturned because the trial was fundamentally unfair. | constitution
Brown v. Board of Education | the decision that racial segregation in public schools violates the equal protection clause | The Court ruled that separate schools are inherently unequal. | A unanimous 1954 ruling overturned the "separate but equal" doctrine in education. | cases
Civil Rights Act of 1964 | the law that banned discrimination in public accommodations and employment | Hotels and restaurants may no longer refuse service on the basis of race. | An employer may not reject applicants because of race, religion or sex. | laws
Voting Rights Act of 1965 | the law that banned literacy tests and authorized federal oversight of elections in places with a history of discrimination | Federal examiners register voters in counties that had blocked Black citizens. | A law suspends tests used to keep minorities from voting. | laws
Title IX | the 1972 law that bans sex discrimination in education programs that receive federal funds | A university must offer women athletic opportunities comparable to men's. | A school risks losing federal money if it treats male and female students unequally. | laws
Letter from Birmingham Jail | the document in which Martin Luther King Jr. defended nonviolent direct action against unjust laws | King answers clergy who called his protests untimely, arguing that justice too long delayed is justice denied. | A letter distinguishes just laws from unjust ones and explains why the latter may be disobeyed. | movements
civil disobedience | the deliberate, nonviolent breaking of a law considered unjust, with acceptance of the penalty | Protesters sit at a segregated lunch counter and accept arrest. | Marchers defy an order banning their demonstration and go peacefully to jail. | movements
affirmative action | policies meant to increase opportunities for groups that have faced discrimination | An employer makes a special effort to recruit qualified applicants from underrepresented groups. | A program sets out to widen access to education for groups long excluded from it. | policies
de jure segregation | separation of groups that is required by law | A state statute orders separate railroad cars for Black and white passengers. | Laws assign children to different schools according to race. | policies
de facto segregation | separation of groups that results from circumstances such as housing patterns, not from law | Schools are largely of one race because neighborhoods are. | No statute requires it, yet a city's districts remain divided by race. | policies
Nineteenth Amendment | the amendment that guaranteed women the right to vote | After decades of campaigning, women vote in the 1920 election nationwide. | A constitutional change bars denying the vote on account of sex. | constitution
Emancipation Proclamation | Lincoln's 1863 wartime order declaring enslaved people free in the states then in rebellion | Acting as commander in chief, a president declares that people held as slaves in rebelling states "are, and henceforward shall be free." | A wartime order frees enslaved people only where a rebellion is under way, so an amendment is later needed to end slavery everywhere. | constitution
"""),
    # ---- Unit 4: Political Ideologies and Beliefs -----------------------------------------------
    _t("gov_ideology", "Ideology, Public Opinion & Policy",
       "People's political beliefs come from their upbringing and experiences, and they shape views on what "
       "government should do. Polls measure those views, well or badly.", """
political socialization | the process by which people acquire their political beliefs | A child adopts the party loyalty of her parents. | A person's views are shaped by family, school, friends and the news. | beliefs
liberal ideology | the belief that the national government should do more to regulate the economy and to meet social needs such as health and education | A voter favors more spending on social programs and stricter rules for business. | A candidate calls for expanded public health insurance. | ideologies
conservative ideology | the belief that the national government should do less in the economy and in social policy, leaving more to markets, families and the states | A voter wants lower taxes and fewer business regulations and supports laws that uphold traditional social values. | A candidate wants lower taxes, fewer federal rules and more decisions about schools left to the states. | ideologies
libertarian ideology | the belief that government should stay out of both economic and personal matters as far as possible | A voter opposes both business regulation and laws restricting private behavior. | A candidate wants minimal taxes and minimal government in every area of life. | ideologies
free enterprise | an economic system in which individuals and businesses compete in markets with little government regulation | A voter says that prices and wages should be set by buyers and sellers, not by a government board. | A shop owner argues that anyone should be free to open a rival store and compete for her customers. | beliefs
The Wealth of Nations | Adam Smith's 1776 book arguing that self-interest and competition in free markets serve the public good | A writer argues that the baker supplies bread out of regard for his own interest, and that competition turns this to everyone's benefit. | A book claims that people seeking their own gain are led, as if by an invisible hand, to promote the good of society. | beliefs
Keynesian economics | the view that government should raise spending or cut taxes to boost demand in a downturn | During a recession, Congress funds public works to create jobs. | An economist urges deficit spending to revive a weak economy. | economics
supply-side economics | the view that cutting taxes and regulation encourages production and growth | A president argues that lower tax rates will lead businesses to invest and hire. | A plan reduces taxes on companies to stimulate output. | economics
fiscal policy | the government's use of taxing and spending to influence the economy | Congress and the president agree on a tax cut and a spending bill. | Lawmakers debate whether to raise taxes to reduce the deficit. | economics
monetary policy | management of the money supply and interest rates, carried out by the Federal Reserve | The central bank raises interest rates to slow inflation. | The Federal Reserve buys bonds to put more money into circulation. | economics
random sample | a sample in which every member of the population has an equal chance of being chosen | A pollster dials telephone numbers generated by chance. | Respondents are selected by lottery from all registered voters. | polling
sampling error | the amount by which a poll's result may differ from the true value because only a sample was questioned | A poll reports its finding as accurate within plus or minus three points. | Two candidates are said to be statistically tied because their gap is within the margin. | polling
tracking poll | a poll repeated over time to measure changes in opinion | A firm questions voters every day of a campaign and reports the trend. | A candidate's support is charted week by week. | polling
exit poll | a survey of voters taken as they leave polling places | Reporters ask people who have just voted which candidate they chose. | Networks project a winner from interviews outside voting stations. | polling
"""),
    # ---- Unit 5: Political Participation -------------------------------------------------------
    _t("gov_participation", "Voting & Political Participation",
       "Voting is the most common form of participation, and who votes is shaped by laws, by resources and by how "
       "much people believe their vote matters.", """
rational-choice voting | voting on the basis of what a citizen sees as his or her own interest | A voter picks the candidate whose tax plan would save her the most money. | A citizen weighs each party's promises and chooses what benefits him. | models
retrospective voting | voting on the basis of how a party or official has performed in the past | A voter turns against the president's party because the economy has worsened. | A mayor is re-elected because crime fell during her term. | models
prospective voting | voting on the basis of what a candidate is expected to do in the future | A voter supports a challenger because of the changes he promises to make. | A citizen chooses the candidate whose plans for the next four years she prefers. | models
straight-ticket voting | voting for the candidates of one party for every office | A voter marks every candidate from the same party on the ballot. | A citizen chooses her party's candidate in every race, from governor down to county clerk. | models
political efficacy | a citizen's belief that his or her participation can make a difference | A woman votes in every election because she is sure her voice counts. | A man writes to his mayor, convinced that officials will listen to people like him. | turnout
voter turnout | the share of eligible voters who cast a ballot | About 60 percent of eligible citizens vote in a presidential election. | Participation drops sharply in midterm and local elections. | turnout
Fifteenth Amendment | the amendment that barred denying the vote on the basis of race | After the Civil War, Black men gained a constitutional guarantee of the vote. | A constitutional change forbids racial restrictions on voting. | amendments
Twenty-Sixth Amendment | the amendment that lowered the voting age to 18 | During the Vietnam War era, 18-year-olds gained the vote. | A constitutional change extends the vote to citizens old enough to be drafted. | amendments
Twenty-Fourth Amendment | the amendment that banned poll taxes in federal elections | Citizens may no longer be charged a fee to vote for president or Congress. | A constitutional change removes a payment that had kept poor citizens from voting. | amendments
linkage institution | a channel that connects citizens to government | Parties, interest groups, elections and the media carry public concerns to officials. | A union brings its members' demands to lawmakers. | turnout
voter registration | the requirement that citizens sign up before they are allowed to vote | A citizen who moves must fill out a form before the next election. | A state lets people sign up to vote when they renew a driver's license. | turnout
political party | an organization that seeks to win elections and control government | A group nominates candidates, writes a platform and mobilizes voters. | An organization recruits people to run for office under its label. | turnout
"""),
    _t("gov_elections", "Elections, Interest Groups & the Media",
       "Election rules, money, organized interests and the news media all shape who wins office and what government "
       "does afterward.", """
closed primary | a primary election in which only registered members of a party may vote | A woman registered with one party asks for the other party's ballot and is told that she may not have it. | An independent voter is turned away from a party's nominating election. | elections
open primary | a primary election in which voters may choose which party's contest to vote in, whatever their registration | A voter decides on election day which party's ballot to take. | Independents help choose a party's nominee. | elections
caucus | a meeting of party members to choose candidates or delegates | Neighbors gather in a school gym to debate and declare their support for candidates. | Party members meet in person, instead of casting secret ballots, to select delegates. | elections
Electoral College | the body of electors that formally chooses the president | A candidate wins the presidency with 270 electoral votes while losing the national popular vote. | Each state has as many electors as it has members of Congress. | elections
winner-take-all | the rule by which the candidate with the most votes in a state receives all of its electoral votes | A candidate who wins a state by one percent receives every one of its electors. | Campaigns concentrate on closely divided states because second place earns nothing. | elections
incumbency advantage | the edge that current officeholders have in elections | A representative wins re-election easily thanks to name recognition and fundraising. | More than nine in ten House members who run again keep their seats. | elections
political action committee | an organization that raises money and gives limited amounts directly to candidates | A group formed by a corporation or union donates to campaigns within legal limits. | A committee collects contributions from members of a trade association for candidates. | money
super PAC | a committee that may raise and spend unlimited sums to support or oppose candidates but may not coordinate with them | A group spends millions on advertising for a candidate without consulting the campaign. | Wealthy donors give unlimited amounts to an independent committee. | money
Citizens United v. FEC | the decision that independent political spending by corporations and unions is protected speech | The Court struck down limits on corporate spending on political advertisements. | A ruling opened the way for unlimited independent expenditures in campaigns. | money
free-rider problem | the tendency of people to enjoy a group's benefits without contributing to it | Workers gain from a union's contract without paying dues. | People enjoy cleaner air won by an environmental group they never joined. | groups
lobbying | attempts to influence the decisions of public officials | A representative of an industry meets lawmakers to argue against a bill. | An interest group provides research and testimony to a committee. | groups
horse-race journalism | news coverage that focuses on who is ahead in a campaign instead of on policy | Reports dwell on poll numbers and campaign strategy. | A broadcast spends more time on who is winning than on what candidates propose. | media
"""),
]

FAMILIES = table_of(*TOPICS)

UNITS = [
    ("gov_u1", "Unit 1 · Foundations of American Democracy", ["gov_foundations", "gov_federalism"]),
    ("gov_u2", "Unit 2 · Interactions Among Branches", ["gov_congress", "gov_presidency", "gov_judiciary"]),
    ("gov_u3", "Unit 3 · Civil Liberties & Civil Rights", ["gov_liberties", "gov_rights"]),
    ("gov_u4", "Unit 4 · Political Ideologies & Beliefs", ["gov_ideology"]),
    ("gov_u5", "Unit 5 · Political Participation", ["gov_participation", "gov_elections"]),
]
