"""AP English Language: sets for the skills that few questions tested (v3.21).

The official skills are 1.A to 8.C (content/coverage/aplang.json). These were thin or missing:
6.C methods of development in one's own writing, 7.C and 8.C grammar and punctuation, and 7.B how
clauses are joined. Two reading passages of twelve questions and three student drafts of eight
supply them; the exam asks such questions in sets, so the sets hold the other skills too.

They are written as in lang_reading2.py and lang_writing2.py and tested with those (test_lang2.py):
a question is (skill key, prompt, right answer, [(wrong answer, note) x3], explanation). Sources of
the facts: docs/fact-checks/v321-aplang.md. The three schools and every person in the drafts are
invented; so is the proofreader who speaks in "The Comma That Was Not There".
"""
from __future__ import annotations

from .lang_sets import SKILLS, SUBSKILLS, TERM, stimulus
from .lang_texts import TEXTS

READINGS3 = [
    {"id": "windstorm", "tier": "medium", "title": "A Wind-Storm in the Forests", "source": "John Muir, 1894", "era": "earlier",
     "key": "windstorm", "paragraphs": TEXTS["windstorm"].split("\n\n"),
     "note": "From The Mountains of California. “Aeolian” means made by the wind; a bobolink is a small songbird.",
     "questions": [
        ("sit", "In paragraph 1, the words “I lost no time in pushing out into the woods to enjoy it” introduce Muir as someone who",
         "goes to meet what most people would shelter from",
         [("wishes to show his courage to the friend who is his host", "The friend appears only as the owner of the house, and no one is there to be impressed."),
          ("has been waiting in that valley for a storm of this kind", "He “chanced” to be there, and the storm found him by luck."),
          ("must finish his study before the weather changes", "He goes out “to enjoy it”; no task is mentioned.")],
         "Others would hear a storm begin and stay in. The next sentence even makes sheltering “beneath a roof” sound the poorer choice."),
        ("cla", "The claim that “the danger to life and limb is hardly greater than one would experience crouching deprecatingly beneath a roof” serves to",
         "answer the thought that going out in such a storm is reckless",
         [("warn readers that houses in the mountains are badly built", "The roof stands for shelter in general; nothing is said against this house."),
          ("admit that he was more afraid that morning than he appeared", "He makes light of the danger and says that he went out “to enjoy it.”"),
          ("give the reason that his friend refused to come with him", "The friend’s wishes are never mentioned.")],
         "Readers are likely to think that he is taking a foolish risk. He meets the objection before he goes on with the story."),
        ("rea", "What does the account of choosing a tree (paragraph 2) contribute to the passage?",
         "It shows that an act which sounds wild was carefully considered.",
         [("It shows that he had never before climbed a tree in the mountains.", "He was “accustomed to climb trees in making botanical studies.”"),
          ("It holds up the story to make readers fear that he will fall.", "The pause adds interest, but he tells us that he “experienced no difficulty.”"),
          ("It explains how a gale harms one kind of tree more than another.", "He weighs the trees as places to climb; what the storm does to each kind is not the subject.")],
         "“The choice of a tree was a serious matter”: he rejects several for good reasons and picks one of a group that would hold each other up."),
        ("sty", "In the sentence that begins “One whose instep was not very strong,” Muir joins the clauses with semicolons. The effect is to",
         "let each kind of tree he rejects stand as one step in a single act of judging",
         [("show that he made up his mind too quickly to form complete sentences", "Every clause is complete, and he made his choice “after cautiously casting about.”"),
          ("rank the trees in order, from the least dangerous to the most", "The clauses give different kinds of fault: a weak footing, no low branches, a poor view."),
          ("keep the facts about the trees apart from his feelings about them", "All of the clauses give reasons for rejecting a tree; no feelings are expressed in them.")],
         "“One ...; another ...; while others ...”: the matching clauses pass before the reader as the trees passed before him."),
        ("sty", "The comparison “like a bobolink on a reed” (paragraph 2) helps readers imagine Muir as",
         "small and light, moving with the tree as if he belonged there",
         [("helpless, about to be thrown to the ground by the next gust", "He calls the motion “noble” and an “exhilaration,” and his muscles are “firm braced.”"),
          ("foolish, a grown man who has tried to behave like a bird", "He does not laugh at himself; he says that he had never enjoyed a motion so much."),
          ("noisy, singing aloud to be heard above the storm", "The bird is on a reed, holding on; nothing is said about its song.")],
         "A small bird rides a bending reed without harm, and so does he."),
        ("cla", "Muir supports the claim that he “felt sure” of the tree-top (paragraph 3) by",
         "recalling greater strains that trees of its kind had survived",
         [("giving the size of the arc through which it swung", "The “twenty to thirty degrees” tell how far it moved, not why it would hold."),
          ("relying on what the people of the valley had told him", "No one else is quoted. He had “seen” the other trees himself."),
          ("reasoning that a young tree is stronger than an old one", "He mentions that the trees were young, but he does not rest his trust on that.")],
         "He had “seen others of the same species still more severely tried” by heavy snow “without breaking a fiber.”"),
        ("sty", "In the first sentence of paragraph 3, the words between the dashes (“bent almost to the ground indeed, in heavy snows”) serve to",
         "bring in his proof just where a reader may doubt him",
         [("mark the moment at which he begins to think that he has been wrong", "The words support his confidence, and the sentence ends “without breaking a fiber.”"),
          ("set off a detail of the winter that has little to do with his claim", "The snow is the very test that those trees had passed."),
          ("show that he is repeating a story which he has some reason to doubt", "He has “seen” the trees himself, and “indeed” insists on it.")],
         "The dashes break into the claim to say how severely such trees had been tried, and then the claim is finished."),
        ("rea", "In paragraph 3, Muir describes the moving forest by comparing it with grain and with the sea. This method suits his purpose because it",
         "gives a shape to the wind, which cannot itself be seen",
         [("proves that the forest is more dangerous than the sea", "Neither the grain nor the sea-waves are shown as dangerous."),
          ("lets him describe the view without giving his opinion of it", "His opinion is everywhere, from “superb outlook” to “silvery splendor.”"),
          ("teaches readers to tell the different trees apart at a distance", "Here the trees are seen all together, as one moving surface.")],
         "The “ripples,” “swelling undulations” and “foam” are the paths of the air, made visible by the light on the needles."),
        ("cla", "Which of the following best states the idea to which paragraph 4 leads?",
         "Trees move and people move, and the difference is smaller than we suppose.",
         [("Trees live better than people do, since they are content to stay in one place.", "He says the opposite: trees “are travelers” and “make many journeys.”"),
          ("Trees and people alike are carried through space by the turning of the earth.", "The first words suggest this, but his new thought is about trees “in the ordinary sense” of travel."),
          ("Trees should be studied by those who are willing to travel a long way to see them.", "He gives no advice here, and he speaks lightly of human journeys.")],
         "The trees travel a little, and our journeys “are only little more than tree-wavings.”"),
        ("sty", "The words after the dash at the end of paragraph 4 (“many of them not so much”) have the effect of",
         "bringing human journeys down one step further",
         [("correcting a mistake that he has just made about trees", "The words are about “our own little journeys,” not about the trees."),
          ("leaving the sentence unfinished, as if the storm had cut it off", "The thought is complete; the dash adds to it."),
          ("beginning an example that the next paragraph will develop", "The next paragraph turns to the end of the storm.")],
         "He has just called our journeys “only little more” than the waving of trees. The dash lets him add, as an afterthought, that many are less."),
        ("rea", "Paragraphs 5 and 6 complete the passage by moving from",
         "the excitement of the storm to a calm that shows what it has left",
         [("what he saw from the tree to what scholars have learned about it since", "No scholars appear; he is still in the woods on the same day."),
          ("the beauty of the forest to the damage that has been done to it", "The “ruin” is “forgotten,” and the woods look “so fresh, so joyous.”"),
          ("his own feelings to the feelings of the friend with whom he was staying", "He does not return to the friend’s house in the passage.")],
         "The storm-tones die away, the trees stand “hushed and tranquil,” and he finds the woods more alive than before."),
        ("sit", "By writing “the so-called ruin of the storm” (paragraph 6), Muir shows that he has in mind readers who",
         "think of a storm only as something that destroys",
         [("have lost their homes in a storm like this one", "The passage is about trees, and no loss of a house is mentioned."),
          ("know the forests of the Sierra as well as he does", "He explains the place and the trees as one would to strangers."),
          ("wish to know how the forest might be repaired", "In his view nothing needs repair: the woods seem “immortal.”")],
         "“So-called” holds the common word at a distance. He has spent the passage giving such readers another way to see a storm."),
     ]},
    {"id": "comma", "tier": "hard", "title": "The Comma That Was Not There", "source": "an essay written for this app", "era": "later",
     "key": None, "note": "A retired proofreader writes for a magazine about work.",
     "paragraphs": """
The most expensive comma I know of is one that nobody typed. In 2014 some drivers who delivered milk for a dairy in Portland, Maine, went to court over their overtime pay. The law in that state says that most people must be paid extra for long weeks, and then it lists the kinds of work that are left out. The list is about food. In those days it read, in part: “canning, processing, preserving, freezing, drying, marketing, storing, packing for shipment or distribution.”

Read the end of it again, slowly, the way you would read a lease. Are there two jobs there, or one? If distribution is a job by itself, then it is on the list, the drivers are left out, and the dairy owes them nothing more. If it is only one of the two things that packing is done for, then the list says nothing about people who drive trucks, and they are owed years of overtime. A comma after “shipment” would have settled the matter, and it would have settled it for the dairy. There was no comma.

I proofread contracts for a transit workers’ union for twenty-six years, in a room over a tire shop, and I would like to say that I would have caught it. I am not sure. A reader’s eye slides over a gap like that, because the mind is generous and supplies whatever the page forgot. We worked in pairs for just that reason. One of us read the contract aloud, marks and all (“comma,” “open quote,” “new line”), while the other followed on the copy with a ruler. Visitors thought it was funny. It was the only way I ever found to hear something that was not there.

The dairy had a fair argument. The state’s own manual told the people who draft its laws to leave out the last comma in a list, so a missing comma proved nothing. The drivers had one too: every job on the list was an “-ing” word (canning, storing, packing), and “distribution” was not. In 2017 the judges decided that the sentence could honestly be read either way; and in Maine a law about wages that can be read either way must be read in favor of the worker. “For want of a comma,” one of them wrote, “we have this case.” The dairy settled for five million dollars.

That is where people stop when they tell the story, usually as a joke about grammarians. I think the joke lets somebody off. A comma has no power of its own; a tired typist can drop one, and a line in a manual can forbid them by the thousand. What the case shows is that an unclear sentence gets paid for sooner or later, and seldom by the person who wrote it. Whoever left that list as it was went home at five o’clock. The drivers went to court, and they were there for three years.

Maine has since rewritten the list. I looked up the new version, expecting to find the comma in its place at last. It is not there. The legislature took out all the other commas as well and put a semicolon after every item, like a man who has locked himself out once and now wears his keys on a chain. “Distribution” has become “distributing,” a job like the rest, fenced off from packing, and nobody can mistake it for a reason anymore. The next driver who goes to court over that list will lose.

I think it is a worse law than the old one. I read it aloud in my kitchen, marks and all, and I could not find a thing wrong with the sentence.
""".strip().split("\n\n"),
     "questions": [
        ("sty", "At the end of paragraph 1, the writer gives the list after a colon, in quotation marks, instead of putting it in her own words. This choice allows readers to",
         "test the disputed words for themselves",
         [("see that she doubts whether it was ever a law", "The marks show that the words are quoted exactly, not that she questions them."),
          ("hear how the drivers described their work in court", "The words are the law’s, and the drivers are the ones it seems to leave out."),
          ("skip a passage that only a lawyer needs to follow", "She asks them to “read the end of it again, slowly.”")],
         "The whole case turns on how the sentence is written, so a summary would have hidden the very thing in question."),
        ("rea", "Paragraph 2 is developed mainly by",
         "setting out two readings of one phrase and what follows from each",
         [("describing the work that drivers do and comparing it with the work of packers", "The two kinds of work are named but not described."),
          ("stating the dairy’s case in full and then showing where it goes wrong", "Both readings are given evenly, and neither is said to be mistaken."),
          ("defining the word “distribution” and then testing the definition on examples", "The question is where the word belongs in the sentence, not what it means.")],
         "“If distribution is a job by itself ... If it is only one of the two things that packing is done for”: each reading is followed to its result."),
        ("sit", "When she says that she would like to claim she “would have caught it” and then adds “I am not sure” (paragraph 3), the writer",
         "gains trust by claiming no more skill than she has",
         [("suggests that her twenty-six years of work taught her very little", "They taught her a method, which the rest of the paragraph describes."),
          ("prepares readers to excuse whoever wrote the law", "She explains how such gaps are missed, but in paragraph 5 she objects to letting “somebody off.”"),
          ("hints that her union’s contracts contained mistakes of the same kind", "She describes how they guarded against such mistakes.")],
         "An expert who admits that the gap is easy to miss is easier to believe about how it was missed."),
        ("sty", "The parentheses in paragraph 3 (“comma,” “open quote,” “new line”) enable the writer to",
         "let readers hear the method without stopping to explain it",
         [("mark the three phrases as less important than the rest of the paragraph", "They are the liveliest detail in it, and the reason that visitors laughed."),
          ("quote the words of a particular contract that she remembers", "No contract is quoted; these are the marks, spoken as words."),
          ("correct the statement that the contract was read aloud", "They show what “aloud” meant: the marks were spoken too.")],
         "Three short samples put the odd sound of the work into the middle of the sentence, and the sentence goes on."),
        ("cla", "In paragraph 4, the state’s drafting manual is evidence for the view that",
         "the missing comma need not mean what the drivers said it meant",
         [("the people who drafted the law had been careless in their work", "If they followed the manual, the comma was left out on purpose."),
          ("the dairy had taken part in writing the list of jobs left out", "Nothing connects the dairy with the drafting of the law."),
          ("the last comma in a list is a matter of taste and not of meaning", "She has just shown that a comma there “would have settled the matter.”")],
         "If drafters were told to leave that comma out, its absence says nothing about whether distribution was a separate job. That helped the dairy."),
        ("cla", "The drivers’ argument about “-ing” words depends on the idea that",
         "things of the same kind in a list are put in the same form",
         [("the first word of a list decides the meaning of the last", "They compared “distribution” with every job on the list, not with the first."),
          ("a word that ends in “-ing” cannot name a kind of work", "Canning and storing are both kinds of work on the list."),
          ("a law should be read as its writers would have explained it", "They argued from the form of the words on the page.")],
         "Since every job looked alike and “distribution” did not, it could be taken as something other than a job: a purpose of the packing."),
        ("sty", "In the sentence that begins “In 2017 the judges decided,” the words “read either way” appear on both sides of the semicolon. The repetition",
         "makes the second clause the rule that turns the first into a decision",
         [("weakens the decision by admitting that it might have gone the other way", "The first clause does say that both readings were honest, but the second shows why the case still had only one ending."),
          ("sets what the judges believed against the rule that they had to follow", "The judges did not lean to one side; the rule told them what to do with a doubt."),
          ("gives two separate reasons, either of which would have decided the case", "Neither would have been enough: the rule applies only because the sentence is unclear.")],
         "The sentence can be read either way; a law that can be read either way is read for the worker. The repeated words lock the two clauses together."),
        ("rea", "Paragraph 5 is important to the line of reasoning because it",
         "sets aside the lesson usually drawn from the case and offers another",
         [("answers the dairy’s argument, which paragraph 4 had left standing", "The dairy’s argument is not mentioned again; its case has been settled."),
          ("describes a second case that had the same cause as the first", "She stays with the same case and asks what it means."),
          ("returns to the joke about grammarians in order to defend it", "She thinks that the joke “lets somebody off.”")],
         "Most people tell the story to show how powerful a comma is. She says that a comma “has no power of its own” and turns to who pays for an unclear sentence."),
        ("cla", "Which of the following best states the claim that the writer draws from the case in paragraph 5?",
         "The price of unclear writing is usually paid by someone other than the writer.",
         [("A single comma has more power over people’s lives than most of them suppose.", "This is the common moral, and she rejects it: “A comma has no power of its own.”"),
          ("Laws about wages should be drafted by people who have done the work themselves.", "She says nothing about who ought to draft them."),
          ("The drivers deserved a good deal more than the five million dollars they received.", "She gives the amount and does not judge it.")],
         "“An unclear sentence gets paid for sooner or later, and seldom by the person who wrote it.”"),
        ("sty", "The comparison with “a man who has locked himself out once and now wears his keys on a chain” (paragraph 6) presents the new version of the list as",
         "sensible, and a little comic in its thoroughness",
         [("careless, since it leaves the old mistake where it was", "The new list cannot be misread; that is its one virtue."),
          ("sly, since it hides a change that hurts the drivers", "The change is in plain sight, and the man with the chain is not a cheat."),
          ("brave, since it breaks with the way that lists are written", "The man on the chain is not bold; he is making sure that he is never caught again.")],
         "The chain is more than the trouble calls for, and yet it works. She smiles at the semicolons and grants that they do the job."),
        ("rea", "The statement that the next driver to go to court “will lose” complicates the passage by showing that",
         "a sentence may be made clear and the result still be unfair",
         [("the legislature made a new mistake while it was correcting the old one", "She finds nothing wrong with the new sentence; what she dislikes is what it says."),
          ("the drivers would have done better to accept a smaller sum", "Those drivers won. The remark is about those who come after them."),
          ("clear writing matters less than she has claimed", "She still admires the clear sentence. Clearness and fairness turn out to be different things.")],
         "So far, clearness has seemed to be on the side of the workers. Now the list is clear, and it is clear against them."),
        ("sit", "The final paragraph presents the writer as someone who can",
         "separate what a law says from how well it says it",
         [("see the dispute at last from the dairy’s point of view", "She calls the new law “worse,” which is not the dairy’s view."),
          ("care about sentences while forgetting whom they affect", "Her first words are about the law, and it is the drivers whom it hurts."),
          ("sense a fault in the new sentence that she has failed to find", "She read it with her old method and is satisfied that there is none.")],
         "She dislikes the law and passes the sentence. That is the honesty of her old job, in which the wording was hers to check and the terms were not."),
     ]},
]

DRAFTS3 = [
    {"id": "lostfound", "tier": "easy", "title": "The Lost and Found", "text": """
(1) The lost and found at Weller High is a closet behind the front office. (2) I sort it on Fridays. (3) By December it held one hundred and forty-six things, and I counted them twice because I did not believe it. (4) There is a lot in there.

(5) You would think that it would be full of gloves. (6) There are gloves, but there are also thirty-one water bottles, a trombone mouthpiece, two winter coats and a single ski boot. (7) Most of the things in the closet are of three kinds. (8) Some were lost. (9) Some were forgotten, which is different, because the owner knows where the thing is and keeps not coming. (10) Some were left there on purpose.

(11) The rule now is that on the last day of each semester everything goes into trash bags, and a custodian takes it out back. (12) That seems wasteful to me. (13) Last June the bags filled a whole dumpster. (14) The secretary told me that in January she saw a student walk past in a sweatshirt because he did not own a coat. (15) There were two coats in the closet that day.

(16) We should hold a giveaway. (17) For the last three days of the semester the things could be laid out on tables in the cafeteria. (18) On the first two days people could claim what is theirs. (19) On the third day anyone could take anything, and nobody would ask why. (20) Some parents may worry that something valuable will go to the wrong person. (21) The office already keeps phones, keys and wallets in a locked drawer, and that would not change.

(22) It would take six tables and a sign. (23) I will make the sign.
""".strip(), "questions": [
        ("aud", "The draft will be printed in the school paper. Which sentence, added before sentence 1, would best draw student readers in?",
         "Somewhere in this building a ski boot is waiting for its owner.",
         [("Every school has some place where things that have been lost are kept.", "It tells students what they know already."),
          ("Students at our school ought to be more careful with the things that they own.", "It scolds the readers whom the writer needs."),
          ("This article will explain what is wrong with our lost and found.", "It announces the subject and gives no reason to care about it.")],
         "One odd thing makes readers want to know more, and it leads to the closet in sentence 1."),
        ("evi", "Which choice would best replace sentence 4 as the thesis of the draft?",
         "Before any of it is thrown away, students should have the chance to take it home.",
         [("Nobody should be able to lose so many things in only four months of school.", "The draft does not argue that students should lose less."),
          ("The closet behind the front office ought to be made a good deal larger than it is.", "The draft is about what becomes of the things, not about room for them."),
          ("A person can learn a great deal about a school from what its students lose.", "It is an interesting remark, but nothing after it tries to show this.")],
         "It states the change that the draft proposes, and paragraph 4 says how it would work."),
        ("rev", "The writer wants to put sentences 7 to 10 into one short sentence. Which version is punctuated correctly?",
         "Most of the things in the closet are of three kinds: the lost, the forgotten and the abandoned.",
         [("Most of the things in the closet are of three kinds; the lost, the forgotten and the abandoned.", "A semicolon needs a complete sentence after it, and a list is not one."),
          ("Most of the things in the closet are of: three kinds, the lost, the forgotten and the abandoned.", "The colon comes in the middle of the statement that should lead up to it."),
          ("Most of the things in the closet are of three kinds the lost, the forgotten and the abandoned.", "Without a mark after “kinds,” the statement runs into the list.")],
         "The words before the colon make a complete statement, and the list after it names the three kinds."),
        ("org", "The writer is thinking of cutting sentences 8 to 10, which sort the things into kinds. What is the best reason to keep them?",
         "They show that many of the things have no one coming back for them.",
         [("They show that students lose more things now than they did before.", "Nothing is said about earlier years."),
          ("They tell how one of the things came to be in the closet.", "They describe three kinds of things, and follow no single one."),
          ("They compare this closet with the ones at other schools.", "Only the closet at Weller High is mentioned.")],
         "Sorting is useful here because in two of the three kinds, the forgotten and the abandoned, the owner knows where the thing is and does not come. That is why a giveaway makes sense."),
        ("evi", "Which addition after sentence 13 would best support the claim that the rule is wasteful?",
         "I opened one bag and found a calculator that still worked.",
         [("The city empties the dumpster on Tuesdays and Fridays.", "When it is emptied does not show that good things were in it."),
          ("The custodians do not like this part of their job either.", "It tells how they feel about the work, not what is wasted."),
          ("Throwing things away is one of the worst habits that people have.", "It repeats the complaint in general terms and gives no evidence.")],
         "A working calculator in a trash bag is waste that a reader can see."),
        ("org", "Which transition would best begin sentence 15 to bring out its relation to sentence 14?",
         "Meanwhile,",
         [("Therefore,", "The coats were not in the closet because the student had none."),
          ("For example,", "Coats in a closet are not an example of a student without a coat."),
          ("Similarly,", "He had no coat and the closet had two, so the cases are opposite.")],
         "The two facts belong to the same day, and “Meanwhile” sets them side by side."),
        ("rev", "The writer wants to add the secretary’s name, Mrs. Abbott, to sentence 14. Which version is punctuated correctly?",
         "The secretary, Mrs. Abbott, told me that in January she saw a student walk past in a sweatshirt.",
         [("The secretary, Mrs. Abbott told me that in January she saw a student walk past in a sweatshirt.", "The comma before the name opens an interruption that is never closed."),
          ("The secretary Mrs. Abbott, told me that in January she saw a student walk past in a sweatshirt.", "A single comma now separates the subject from its verb."),
          ("The secretary, Mrs. Abbott, told me, that in January she saw a student walk past in a sweatshirt.", "The last comma cuts the verb off from what she said.")],
         "The name is extra information, so it takes a comma on each side."),
        ("aud", "The principal will read the draft too. Which addition after sentence 22 would answer the question that a principal is most likely to ask?",
         "The student council has offered to set the tables up and to put them away.",
         [("The cafeteria has looked the same for as long as anyone here can remember.", "It has nothing to do with whether the plan can be carried out."),
          ("The principal has surely lost something herself at one time or another.", "It is friendly, but it does not help her decide."),
          ("The trombone mouthpiece has been in the closet since the beginning of October.", "One more detail about the closet does not tell her who will do the work.")],
         "A principal who hears of six tables will want to know who is going to carry them."),
     ]},
    {"id": "cursive", "tier": "medium", "title": "Somebody Else’s Mail", "text": """
(1) On Saturdays I sit in the basement of the county history museum and read other people’s mail. (2) The letters were written between 1880 and 1915, and nearly all of them are in cursive. (3) My job is to type what they say so that somebody can search for it. (4) Cursive is an interesting subject.

(5) When most states adopted the Common Core standards around 2010, cursive was not in them, and a lot of schools stopped teaching it. (6) Several states have since brought it back. (7) California passed a law in 2023. (8) The usual reasons are that cursive is faster than printing and that a signature needs it. (9) I type faster than I do either one, and my signature is a line with a bump in it.

(10) There is a better reason and it has nothing to do with writing. (11) Reading cursive and writing it are two separate skills. (12) Writing it takes months of practice. (13) The hand has to learn every letter and every join. (14) I learned to read it in about four afternoons. (15) My supervisor gave me a chart of the old capital letters and a stack of grocery lists. (16) After that I was slow, but I could get through a letter.

(17) That is the part that I think schools should teach. (18) It would fit into one week of a history class. (19) The class could start with a page that has already been typed, so that students could check themselves, and then go on to one that has not. (20) The National Archives puts handwritten records online and asks volunteers to transcribe them. (21) So there is no shortage of pages.

(22) Last month I read a letter from a girl named Odile, who was sixteen in 1902. (23) She had failed geometry and did not want her aunt to know. (24) I may be the first person in a hundred years who does.
""".strip(), "questions": [
        ("aud", "What is the main effect of opening the draft with sentences 1 to 3 instead of sentence 5?",
         "Readers meet a person who needs the skill before they hear an argument about schools.",
         [("Readers are told the thesis at once, so that the rest of the draft can be read as proof.", "The position on schools is not given until paragraph 4."),
          ("Readers are warned that the writer’s job is too unusual to be a fair example.", "The writer offers the job as a reason to listen, and apologizes for nothing."),
          ("Readers who dislike history are shown that the writer feels the same way.", "Somebody who spends Saturdays on old letters does not dislike history.")],
         "“Other people’s mail” is a small surprise, and it shows what reading cursive is good for before anyone asks why it should be taught."),
        ("evi", "Which choice would best replace sentence 4 as the thesis of the draft?",
         "Schools should spend a week teaching students to read cursive, even if they never teach them to write it.",
         [("Schools should bring back cursive, which is both a beautiful and a useful part of our past.", "It drops the difference between reading and writing, on which the draft depends."),
          ("Schools made a mistake when they stopped teaching cursive after the new standards came in.", "The draft reports the change and does not argue that writing cursive should have been kept."),
          ("Schools and states have not been able to agree about whether cursive is worth the time.", "It reports a disagreement and takes no side in it.")],
         "It says what should be taught, for how long, and what may be left out, and each of these is taken up later."),
        ("evi", "The writer wants to concede something to people who favor teaching students to write in cursive. Which sentence, added after sentence 9, does so without giving up the writer’s position?",
         "Some students do enjoy learning to write it, and nothing I propose would stop them.",
         [("Some students would rather write it than type, so perhaps schools should teach both skills after all.", "It gives up the point that reading is enough."),
          ("Some people will defend any old habit for no better reason than that it is old.", "It insults the readers to whom it should be conceding something."),
          ("Some states never stopped teaching it, and there are schools in every state that still do.", "It reports what schools do and grants nothing to the other side.")],
         "It allows that writing cursive has some value and leaves the proposal as it was."),
        ("rev", "Which revision of sentence 10 is punctuated correctly?",
         "There is a better reason, and it has nothing to do with writing.",
         [("There is a better reason, it has nothing to do with writing.", "A comma alone cannot join two complete sentences."),
          ("There is a better reason and, it has nothing to do with writing.", "The comma belongs before “and,” where the second statement begins."),
          ("There is a better reason; and has nothing to do with writing.", "The words after the semicolon have lost their subject and are no longer a sentence.")],
         "Two complete statements are joined by a comma together with “and.”"),
        ("org", "Paragraph 3 is developed by comparing reading cursive with writing it. Which sentence, added after sentence 13, would strengthen the comparison?",
         "The eye has only to recognize what another hand has made.",
         [("The pens that people used in 1900 had to be dipped in ink again and again.", "It is about pens, and says nothing about reading."),
          ("The letters in the museum were written by people of every age and trade.", "Who wrote the letters does not help to compare the two skills."),
          ("The chart of capital letters was drawn by the woman who had my job before me.", "The chart comes in later, and its history is beside the point.")],
         "A comparison looks at both things in the same respect. Sentence 13 says what the hand must learn; this one says how much less is asked of the eye."),
        ("rev", "The writer wants to explain the word “join” in sentence 13 without starting a new sentence. Which version does so most clearly?",
         "The hand has to learn every letter and every join (the stroke that ties one letter to the next).",
         [("The hand has to learn every letter and every join the stroke that ties one letter to the next.", "With nothing between them, the word and its explanation run together."),
          ("The hand has to learn every letter; and every join, the stroke that ties one letter to the next.", "The semicolon separates two things that both belong to “has to learn.”"),
          ("The hand has to learn every letter and every join, and the stroke that ties one letter to the next.", "“And” makes the explanation look like a third thing to learn.")],
         "Parentheses mark the words as an explanation that the sentence could do without."),
        ("aud", "A history teacher may object that there is no week to spare. Which addition after sentence 18 would answer this reader best?",
         "Most classes read old letters anyway; for that week they would read them in the original hand.",
         [("It would give the students a change from the usual round of notes, quizzes and tests.", "It names a benefit and leaves the question of time where it was."),
          ("It would be time well spent, since nothing that is worth learning is ever quick.", "It tells a busy teacher that the matter is not serious."),
          ("It would take less time than the movies that some teachers show at the end of the year.", "It accuses the reader of wasting time.")],
         "It shows that the week would not be added to the course, because the reading is part of the course already."),
        ("org", "The writer is thinking of moving the last paragraph (sentences 22 to 24) to the beginning. Should the writer make this change?",
         "No, because Odile’s letter means more once readers know that few people can read it.",
         [("No, because Odile’s letter has nothing to do with what schools should teach.", "The decision is right but not the reason: the letter is an example of what the skill makes possible."),
          ("Yes, because a draft should open with the most personal story that it has to tell.", "There is no such rule, and sentences 1 to 3 are already a personal beginning."),
          ("Yes, because Odile’s letter proves that cursive can be learned in four afternoons.", "The letter shows what there is to read, not how long it takes to learn.")],
         "At the end, the letter shows what is at stake: an ordinary person who can be heard again by anyone who learns the letters."),
     ]},
    {"id": "rain", "tier": "hard", "title": "Thirty Percent of What?", "text": """
(1) On Saturday morning the app on my phone said thirty percent, and by noon our game had been called off for rain. (2) “So much for the forecast,” said the coach of the other team. (3) He was wrong. (4) A forecast of thirty percent does not say that the day will be dry. (5) It says that out of ten days like this one, about three will be wet, and we were standing in one of the three. (6) Numbers can be confusing.

(7) He was in good company. (8) In 2005 five researchers published a survey of people stopped on the street in Amsterdam, Athens, Berlin, Milan and New York. (9) They had asked what “a 30% chance of rain tomorrow” means. (10) Only in New York did most people give the answer that forecasters intend. (11) In the other cities the favorite answer was that it would rain for thirty percent of the time, and the next was that it would rain in thirty percent of the area. (12) All of these people knew what thirty percent is. (13) Nobody had told them what it was thirty percent of.

(14) Some would say that forecasters should give up numbers and use words, such as “a slight chance of rain.” (15) That would hide the confusion, it would not cure it. (16) One person’s slight chance is another person’s umbrella. (17) The number is the most honest part of the forecast, because it admits that the forecaster does not know.

(18) What the app needs is one more line. (19) Under the little cloud it could say, “Out of ten days like this, three are wet.” (20) A line like that would help with other numbers that are handed to us without their nouns, such as a doctor’s one in fifty or a store’s forty percent. (21) Weather apps have been downloaded by millions of people.

(22) I have learned to ask the question out loud. (23) Thirty percent of what? (24) It annoys people. (25) It also shows, more often than I expected, that nobody in the room knows.
""".strip(), "questions": [
        ("aud", "How does the opening paragraph treat readers who have made the same mistake as the coach?",
         "It lets them see the mistake in someone else before they learn how common it is.",
         [("It tells them that only a careless person could misread so plain a forecast.", "The next paragraph says that the coach “was in good company.”"),
          ("It assures them that the forecast itself was to blame for the ruined game.", "The writer defends the forecast: “He was wrong.”"),
          ("It asks them to work out the right meaning before the writer supplies it.", "The right meaning is given at once, in sentence 5.")],
         "Readers can agree with the coach, be corrected with him, and find in paragraph 2 that most people would have needed the correction."),
        ("evi", "Which choice would best replace sentence 6 as the thesis of the draft?",
         "A percentage means little until we are told what it is a percentage of, and whoever gives us the number should say.",
         [("A forecast is right more often than people think, and anyone who plans a game should pay more attention to it than that coach did.", "The draft is about what the number means, not about how often it is right."),
          ("A person who cannot understand a percentage should not be surprised to be caught in the rain.", "The draft blames the way the number is given, not the people who receive it."),
          ("A percentage is a poor way to describe the weather, and forecasters would do better to use plain words.", "Paragraph 3 argues against this.")],
         "It covers the misunderstanding in paragraph 2, the remedy in paragraph 4 and the numbers that have nothing to do with rain."),
        ("org", "The writer defines the forecast by saying first what it does not mean (sentence 4) and then what it does (sentence 5). Why does this method suit the purpose of the draft?",
         "Readers already hold the mistaken meaning, so it has to be cleared away before the right one can take its place.",
         [("Readers have never met such a forecast, so they need to hear everything that it might mean before anything else.", "Nearly everyone has seen one; the trouble is that they think they understand it."),
          ("Readers remember a mistake longer than a correction, so the mistake should be given the first place.", "If that were so, it would be a reason to leave the mistake out."),
          ("Readers may side with the coach, so his meaning should be shown to be as good as the forecaster’s.", "The draft says flatly that he was wrong.")],
         "A definition of this kind is useful when a word or a number seems familiar and is misunderstood."),
        ("evi", "Which sentence, added after sentence 11, would best acknowledge a limit of the survey without giving it up?",
         "The survey covered only five cities, and some time ago, but it shows how easily the phrase can be misread.",
         [("The survey was the work of trained researchers, who know how to ask questions in a careful way.", "It praises the survey and names no limit."),
          ("The survey was made some time ago and in only five cities, so there is no telling whether anyone still misreads a forecast.", "It names the limits and throws the evidence away with them."),
          ("The survey proves that people in New York have a better head for numbers than people in Europe.", "It claims more than answers to one question can show.")],
         "It says plainly what the survey cannot show and then claims only what it can."),
        ("rev", "Which revision of sentence 15 corrects its punctuation and keeps its force?",
         "That would hide the confusion; it would not cure it.",
         [("That would hide the confusion it would not cure it.", "Two sentences now run together with nothing between them."),
          ("That would hide the confusion: and it would not cure it.", "What follows a colon should explain what came before; “and” only adds to it."),
          ("That would hide the confusion, however, it would not cure it.", "“However” cannot join two sentences with commas; the fault remains.")],
         "The semicolon joins two complete statements and lets “hide” and “cure” stand against each other."),
        ("org", "The writer is considering deleting sentence 21. Should it be kept or deleted?",
         "Deleted, because how many people have an app does not show that the new line would help them",
         [("Deleted, because it contradicts the statement that the app is hard to understand", "An app can be popular and hard to understand at the same time."),
          ("Kept, because it is one more number that is given to readers without its noun", "“Millions of people” has its noun; it is as clear as it could be."),
          ("Kept, because it gives the evidence that the proposal in sentence 19 needs", "Downloads show that the app is popular, not that people would read the line or gain by it.")],
         "The paragraph is about what a clearer line would do, and the sentence leaves that subject for the popularity of apps."),
        ("rev", "The writer wants to run sentences 22 and 23 together so that the question arrives with emphasis. Which version is punctuated correctly?",
         "I have learned to ask the question out loud: “Thirty percent of what?”",
         [("I have learned to ask the question out loud: “Thirty percent of what”?", "The question mark belongs to the words quoted, so it goes inside the quotation marks."),
          ("I have learned to ask the question out loud; “Thirty percent of what?”", "A semicolon joins two statements. Here the first part introduces the second."),
          ("I have learned to ask the question: out loud, “Thirty percent of what?”", "The colon comes too early and cuts “out loud” off from “ask.”")],
         "The colon makes the reader wait for the question, and the question keeps its own mark inside the quotation marks."),
        ("aud", "What is the main effect of the last paragraph?",
         "It gives readers something that they can do with the next number they are handed.",
         [("It repeats the findings of the survey for readers who may have forgotten them.", "The survey is not mentioned; the paragraph is about the writer’s own habit."),
          ("It admits to readers that the writer does not understand the forecast either.", "Paragraph 1 explains the forecast correctly. The question is for those who give the number."),
          ("It asks readers to complain to the people who make weather apps.", "No complaint is suggested, and the question suits any number at all.")],
         "The title becomes a question that anyone can ask, and the last sentence says why it is worth the annoyance."),
     ]},
]


def _set(s, kind, tags, seconds):
    return {"id": s["id"], "difficulty": s["tier"], "source": stimulus(s), "seconds": seconds,
            "tags": ["english_language", kind, *tags],
            "questions": [(SKILLS[key], SUBSKILLS[key], prompt, right, wrong, why) for key, prompt, right, wrong, why in s["questions"]]}


SETS = {"aplang": [_set(s, "reading", ["reading-" + s["era"]], TERM[s["tier"]]) for s in READINGS3]
        + [_set(d, "writing", ["writing-draft"], 70) for d in DRAFTS3]}

SCREENS = {
    "lang_reasoning": [
        ("How the writer builds it", "A paragraph can be built in several ways: by telling a story, by giving causes and effects, by comparing, by "
         "defining, or by describing. A question may ask which method a paragraph uses, but it will also ask what the method is good for here.",
         ["Story: one case that makes a claim felt. Cause and effect: shows what an act leads to.",
          "Comparison: makes a strange thing familiar, or shows a difference. Look for the respect in which the two are compared.",
          "Definition: settles what a word covers, so that the argument can use it.",
          "Finish the sentence: “The writer compares them in order to ...”"])],
    "lang_organization": [
        ("Choose the way to build it", "When you add to a draft, match the method to the job. To show how something works, compare it with something the "
         "reader knows. To show why it matters, follow a cause to its effects. To settle what a word covers, define it and give cases.",
         ["A comparison looks at both things in the same respect: what the hand must learn, what the eye must learn.",
          "In a story told in order, the added sentence must be the next event, not a comment on it.",
          "A true sentence built in the wrong way breaks the paragraph.",
          "If a question names the method, throw out every choice that uses another one."])],
    "lang_style": [
        ("What the punctuation does", "Questions about punctuation ask what a mark does for this sentence and this reader. Read the sentence without the marked words. "
         "What is lost: a proof, a joke, an example, a doubt?",
         ["Dashes and parentheses break in. Dashes make the interruption louder; parentheses make it quieter.",
          "A colon says: here it is. What follows explains or lists what came before.",
          "A semicolon keeps two complete statements side by side so that they are weighed together.",
          "Quotation marks may hold a word at a distance: the writer is not sure that it is the right one."])],
    "lang_revision": [
        ("Four marks to get right", "A few questions turn on punctuation. Test what stands on each side of the mark. Could it be a sentence by itself?",
         ["A semicolon needs a complete sentence on both sides, unless it separates the items of a long list. A comma alone cannot join two.",
          "A colon needs a complete statement before it; a list or an explanation follows.",
          "Extra information in the middle of a sentence takes a comma on each side, or a dash on each side, or parentheses.",
          "A single comma must not come between a subject and its verb."])],
}
