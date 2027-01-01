# Making one reel

The run makes ONE reel, posts it on the hour, turns on its DM automation, cleans up, and updates the sheet.
Repo clone = REPO. Work in /home/claude/work/NNN-slug (NNN = the row's No., three digits; slug = the comment keyword in lower case).

## 1. Setup
    bash REPO/kit/scripts/setup.sh
    mkdir -p WORK
Java, g++, ffmpeg and the Poppins font are normally there already. If something is missing, install it.

## 2. Script: WORK/script.json
Copy the format of kit/examples/001-array/script.json. Voice am_fenrir, speed 0.9, lang en-us.
- Viewers are complete beginners. No technical words: say "box number", not "index"; "fast" or "slow", not O(n); "go through the row", not "iterate". Say the topic's real name (array, stack...) once or twice so people can search for it.
- Topic reel: 50 to 60 seconds. Everyday problem, picture, how it works, one catch, short recap, comment line.
- Question reel: 45 to 60 seconds. The question with real values, solve it by hand one step at a time, the same idea in code words, one common mistake, comment line.
- Short sentences, spoken style. One idea per line. Pauses 0.25 to 0.5 seconds. Total spoken words 105 to 140.
- "|" splits the captions: 2 to 4 words in each group, at most about 20 letters.
- Write numbers as words ("nine"), so the voice reads them properly.
- Last line: "Comment KEYWORD,|and I'll send you|the code|in your DM." (topic reels: "the notes and code"). KEYWORD in capitals. If the keyword is not a normal spoken word, put a spoken version of that line in "say": {"line number from 0": "..."}.
- The answer must be right. Work it out in code before writing it.
Run: python3 REPO/kit/scripts/voice.py WORK
It prints the timing of every word. Check that it is 40 to 62 seconds. A line marked "estimated" is fine.

## 3. Animation: WORK/scene.py
Start with `from reelkit import *` and define scene(g,t). Read kit/examples/001-array/scene.py and the functions in kit/scripts/reelkit.py first.
Useful: at('word',n) gives the time when a word is spoken; title(); row() with a moving pointer; memory() for a box that remembers one value; codeline(); seq() for values that change; panel(), runs(), text(), badge(), cross(), pop(), ease(), out(), on(); comment_cta() for the end card.
- Tie every movement to the word being said. Something should change at least every 3 seconds.
- Frame 0 must already show the question and the values, because it is the cover.
- Safe area: x 60 to 1020, titles around y 320, main drawing y 450 to 1330. Captions are drawn for you at y 1450. Leave everything below 1550 empty.
- Titles are short: 2 to 5 words, and not a copy of the caption.
- The voice, the captions and the picture must show the same values.
- Fonts: 'Poppins' for words, MONO for code. Poppins has no arrows or emoji: draw arrows with lines.
- Pick a picture that suits the topic: beads for strings, contact cards for hash maps, boxes joined by arrows for linked lists, plates for stacks, people in a line for queues, circles joined by lines for trees.
- Use no real people, brands, logos or known characters.
- SFX = list of ('pop',time,pitch), ('whoosh',time,length), ('thud',time), ('tick',time), ('bell',time).
Look at 12 to 20 frames before rendering: python3 REPO/kit/scripts/reelkit.py still WORK 0 2 5 ...  then Read WORK/stills.png
Fix overlaps, cut-off text, missing symbols and wrong values. Then:
    python3 REPO/kit/scripts/reelkit.py render WORK WORK/reel.mp4
Look at a few frames of the finished file, and check that the length matches the voice.

## 4. Notes page: WORK/page.py
    import sys; sys.path.insert(0,'REPO/kit/scripts')
    from notepage import *
Write JAVA, PYTHON and CPP as complete programs that beginners can run, with short plain comments and lines up to about 45 characters. Call check(JAVA,PYTHON,CPP), which must pass.
Body, in plain words: a picture (boxes() or a small inline SVG, or steps_table() to show values changing), "How it works" as a numbered list (<ol class="steps">), "The code" with code(JAVA,PYTHON,CPP), "A common mistake", and "Try this" with the answer in <details>. Same values as the reel. Section headings are <h2>.
SVG colours: background #0b0e1c, text #fff4db, accents #ffc73d #ff6b5c #33bfad #738cf2 #db80cc.
Then save(slug,title,one_sentence,BODY,REPO). See notes/array.json for a finished one.
The page opens at https://rkdevv-notes.embarko.app/n/?note=slug#slug . Use exactly this form everywhere: the DM button, the sheet and your own checks. Never use /n/?slug, because Instagram removes a name that has no value and people land on an empty page. Embarko itself needs no new deploy.

## 5. Upload
Copy the reel to REPO/reels/NNN-slug.mp4. Add only that file, notes/slug.json and notes/index.json (save() updates it), commit, `git pull --rebase`, push to main.
Check that https://raw.githubusercontent.com/rudrakachhawa/coding-reels-media/main/reels/NNN-slug.mp4 returns the same sha256 as your file.

## 6. Post on the hour
Wait until the slot time (use sleep; never post early). If the reel is ready late, post it as soon as it is ready, up to 35 minutes after the slot. Later than that, do not post: set Status to Failed and say why in "Your notes".
EzzzDM create_post: type REEL, account rk.devv, the raw link, publish_at "now", share_to_feed true, confirm true.
Caption, in this shape:
    (one line: the question or topic with one emoji)

    (one or two plain sentences)

    💬 Comment KEYWORD and I'll send you the code in Java, Python and C++ in your DM.

    #coding #dsa #(topic) #learntocode #codingforbeginners #programming
If create_post times out or fails: call list_posts first. Try again only if no post with this caption exists, at most 3 tries. Never post twice.
Wait until list_posts shows PUBLISHED (check every 30 seconds, up to 8 minutes).

## 7. DM automation
list_instagram_media gives the new reel's id (match the permalink). create_automation:
- name "Reel NNN: title (KEYWORD)", trigger COMMENT, account rk.devv, target_media_id, keywords [keyword in lower case], enabled true
- public_replies ["Check your DMs! 📩"]
- welcome_message: "Hi {first_name}! Your code for "TITLE" is ready. Tap below to get it." button "Send me the code"
- follow_gate enabled, message "Please follow @rk.devv first, then tap the button again to get your code."
- dm_text "Here you go, {first_name}! A simple explanation, plus Java, Python and C++ code you can copy." button "Open notes" with the page link https://rkdevv-notes.embarko.app/n/?note=slug#slug
Check in the reply that status is live.

## 8. Clean up
Only after the new reel is PUBLISHED: delete every other .mp4 in REPO/reels (keep the new one), commit, push. Never delete notes/ or kit/.

## 9. Sheet
Write in the row's own cells: Status Posted, Script (the full spoken text), Solution page, Instagram link, DM automation On. Read the row again just before writing. Never change other rows or the "Your notes" column, except to explain a failure in this row.
If a step fails after posting, keep Status Posted, set DM automation to Failed if that is the part that failed, and explain in "Your notes".
