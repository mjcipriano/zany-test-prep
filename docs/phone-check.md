# Phone check: 15 minutes with the phone in your hand

No one has used a recent version on a real phone. Tests and an emulator cannot tell
whether the app feels slow, whether text is easy to read, or whether a reminder arrives.
This list closes line 6 of [release-readiness.md](release-readiness.md).

**Where to write the answers:** in the last column of the table. On GitHub, open this file,
tap the pencil, type, and commit; or send the numbers and your words to Claude, who fills
it in. A photo or screenshot of anything odd helps more than a description. "Fine" is an
answer.

| | |
|---|---|
| Phone and Android version | |
| App version (Settings → About this app) | |
| Date | |

Have a clock with seconds in sight. Do the steps in order: step 7 needs step 2 done first.

| # | Do this | Look for | Your answer |
|---|---|---|---|
| 1 | **Install** the APK from the [latest release](https://github.com/mjcipriano/zany-test-prep/releases/latest), over the old version if there is one. (Trouble: [install.md](install.md).) | It installs without an error. If you had the app before, your XP and streak are still there. | |
| 2 | **Set a reminder.** Settings → Daily reminder → on, allow notifications, set the time to 10 minutes from now. | Android asks once. The line then says "Every day at" your time. | |
| 3 | **Time the start.** Choose the SAT. Force the app to stop (hold its icon → App info → Force stop). Tap the icon and count until your lessons show. Do it twice. | The two times in seconds. Does the bar under the logo keep moving, or does it freeze? Does Android ever say the app is not responding? | |
| 4 | **One lesson.** Open the first SAT lesson, read the cards, answer three questions, press back, open it again. | Buttons answer at once. No text is cut off. The lesson offers to go on from where you left it. | |
| 5 | **Switch exam.** Tap the title on Home and choose APUSH. Then switch to the ACT and back to APUSH. | Seconds for each switch. A "Loading" card shows if it is slow, and the screen does not freeze. | |
| 6 | **Practice test.** In APUSH: Practice Test → Begin test. Skip ahead until a source has more than one question about it. Answer two questions, then press back. | The source is easy to read and scroll. The clock at the top runs. You can always see how to go on. Back asks before the test is lost. If a page says "Getting the questions ready" first, for how many seconds? | |
| 7 | **The reminder.** Lock the phone when its time is near. Go on with step 8 if it is late, and look again at the end. | Did it come, and at what time? Does tapping it open the app? | |
| 8 | **Free response with documents.** In APUSH: Free response → a Document-Based Question. Open two documents, then type three or four lines in the box at the bottom. | You can see the line you are typing above the keyboard. The Sources button brings the documents back, and closing it returns you to your text. | |
| 9 | **Do not lose the writing.** While the text is there, press the phone's Home button and swipe the app away. Open it again and go back to the task. | The list says "In progress" and your text is all there. | |
| 10 | **Score it.** Show scoring guide → tick two rows → Save score → Done. | The total is right. The list shows "Best 2 of 7" or the like, and no longer "In progress". | |
| 11 | **Large text.** In Android's settings, set the font size to the largest. Look at Home, one question and the free-response task. Set it back. | Nothing overlaps, and no button is off the screen or cut off. | |
| 12 | **Dark mode.** Settings → Theme → Dark. Look at Home, a question with a graph (AP Micro has many) and the scoring guide. | Every word and every line of the graph can be seen. | |
| 13 | **Anything else** that annoyed you, looked wrong or was hard to find. | | |

## What to do with the answers

- A start of more than about 3 seconds in step 3, a frozen bar, or "not responding": say so
  first. [bench_startup.dart](../tools/dev/bench_startup.dart) and the STARTUP lines of the
  "Device smoke test" workflow show where the time goes.
- Everything else that is not "fine" becomes a line in [handoff.md](handoff.md).
- When the table is filled in, line 6 of [release-readiness.md](release-readiness.md) can be
  closed, with the phone, the version and the date as its evidence.
