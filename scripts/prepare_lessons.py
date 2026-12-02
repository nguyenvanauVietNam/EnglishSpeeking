"""Create missing day manuscripts. Existing manuscripts are editorial sources and are preserved."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "LESSONS"
def rows(name):
    lines = (BOOK / name).read_text(encoding="utf8").splitlines()
    return [[c.strip() for c in line.strip("|").split("|")] for line in lines if line.startswith("|")][2:]

def keyed(name):
    return {key: values for key, *values in rows(name)}

dialogues = keyed("dialogues.md")
extension = keyed("extensions.md")
followups = keyed("followup.md")
starter = keyed("introductions.md")
def case_bank(name):
    sections = re.findall(r"^## (\S+)\n([\s\S]*?)(?=^## |\Z)", (BOOK/name).read_text(encoding="utf8"), re.M)
    return {k: re.findall(r"^- (.+)$", v, re.M) for k,v in sections}

situations = case_bank("situations.md")
scenario_lines = case_bank("scenario_lines.md")
assert all(len(v) == len(scenario_lines[k]) for k,v in situations.items())
phrases = defaultdict(list)
for level, en, vi, example in rows("practice.md"):
    phrases[level].append((en, vi, example))
levels = list(phrases)
ipa = [
    ["həˈloʊ","maɪ neɪm ɪz","jɛs pliːz","noʊ θæŋks","ˈsɑri"],
    ["aɪ ˈjuʒuəli","ðɛr ɪz","aɪ laɪk","hɪr ju ɑr","wʌt əˈbaʊt"],
    ["kʊd aɪ","aɪd prɪˈfɝ","ðæt suːts mi","du ju miːn","lɛts traɪ"],
    ["ðə meɪn pɔɪnt ɪz","fɔr ˈɪnstəns","ðæt ˈhæpənd bɪˈkʌz","æz ə rɪˈzʌlt","wʌt aɪ miːn ɪz"],
    ["ɑn ˈbæləns","ˈiːvən ɪf","ə ˈdrɔbæk ɪz","prəˈvaɪdɪd ðæt","kəmˈpɛrd wɪð"],
    ["ðæt ˈhɪndʒɪz ɑn","ə ˈplɔzəbəl əbˈdʒɛkʃən ɪz","tu ði ɪkˈstɛnt ðæt","wɪð ˈhaɪndsaɪt","ˈsʌbdʒɪkt tu rɪˈvjuː"]
]
extra = [
    [("Again, please.","əˈɡɛn pliːz","Xin nhắc lại.","Your name again, please?"),("And you?","ænd ju","Còn bạn?","I'm VyVy. And you?")],
    [("Do you…?","du ju","Bạn có… không?","Do you live nearby?"),("I have…","aɪ hæv","Mình có…","I have a small bag.")],
    [("Is that right?","ɪz ðæt raɪt","Đúng vậy không?","Friday at ten. Is that right?"),("How about…?","haʊ əˈbaʊt","Hay là…?","How about the later one?")],
    [("It depends.","ɪt dɪˈpɛndz","Còn tùy.","It depends on the time available."),("At first,…","æt fɝst","Lúc đầu,…","At first, we didn't know what to do.")],
    [("In practice,…","ɪn ˈpræktɪs","Trên thực tế,…","In practice, we need a fallback."),("Unless…","ənˈlɛs","Trừ khi…","Keep the plan unless the figures change.")],
    [("Arguably,…","ˈɑrɡjuəbli","Có cơ sở để cho rằng…","Arguably, the sample is too narrow."),("In principle,…","ɪn ˈprɪnsəpəl","Về nguyên tắc,…","In principle, the two views are compatible.")]
]
# Each grammar card pairs a Vietnamese speaking cue with a concrete English response.
grammar = {
"PRE_A1":[("Hỏi với what", "Đặt what trước động từ be để hỏi thông tin.", "Hỏi tên → What's your name? / Hỏi màu → What colour is it? / Hỏi giờ → What time is it?"),("Giới thiệu bằng be", "Chọn am với I, is với một người hoặc vật.", "Giới thiệu mình → I'm Nicolas. / Chỉ đồ vật → It's a pen. / Giới thiệu bố → This is my dad."),("Hỏi lại để xác nhận","Đưa is hoặc are lên trước chủ ngữ.","Hỏi tên → Is it VyVy? / Hỏi màu → Is it red? / Hỏi quê → Are you from Hue?")],
"A1":[("Hiện tại đơn","Với he hoặc she, động từ thường ở câu khẳng định thêm -s.","Nói về mình → I work here. / Nói về chị → She works here. / Hỏi về chị → Does she work here?"),("There is và there are","Chọn is cho một vật, are cho nhiều vật.","Một cửa hàng → There is a shop. / Hai công viên → There are two parks. / Hỏi về ngân hàng → Is there a bank?"),("Hỏi ở quá khứ","Dùng did để hỏi và động từ nguyên mẫu ngay sau chủ ngữ.","Hỏi nơi đến → Where did you go? / Nêu nơi đến → I went home. / Hỏi người đi cùng → Who did you go with?")],
"A2":[("Yêu cầu lịch sự","Sau could I hoặc could you, dùng động từ nguyên mẫu.","Xin đổi → Could I change it? / Nhờ kiểm tra → Could you check it? / Xin nhắc lại → Could you repeat the time?"),("Đưa ra lựa chọn","Dùng so sánh hơn và than để so hai lựa chọn.","So giá → This one is cheaper than that one. / So thời gian → The bus takes longer. / Chọn → I'd prefer the earlier one."),("Kể sự việc đang diễn ra","Dùng was hoặc were với động từ -ing để làm nền cho sự kiện ngắn.","Tả bối cảnh → I was waiting. / Thêm sự kiện → The phone rang. / Nối hai ý → I was waiting when the phone rang.")],
"B1":[("Nối lý do với kết quả","Đặt because trước nguyên nhân, so trước kết quả.","Nêu lý do → We stopped because it was late. / Nêu kết quả → It was late, so we stopped. / Hỏi lại → Why did you stop?"),("Đặt giả định","Dùng if + quá khứ và would để bàn một khả năng giả định.","Đặt điều kiện → If we had more time, we could check. / Nêu cách làm → I'd ask the team. / Hỏi ý kiến → What would you change?"),("Sắp thứ tự trong quá khứ","Dùng had + phân từ khi cần chỉ rõ việc xảy ra trước mốc quá khứ khác.","Việc trước → The meeting had ended. / Mốc sau → I arrived at ten. / Nối ý → The meeting had ended by the time I arrived.")],
"B2":[("Giới hạn điều kiện","Dùng provided that để nêu điều kiện cho một cam kết.","Cam kết → We can proceed. / Điều kiện → The figures must match. / Kết hợp → We can proceed provided that the figures match."),("Giả định trái với quá khứ","Dùng if + had + phân từ, rồi would have + phân từ để nhìn lại quyết định.","Giả định → If we had checked earlier, we would have noticed. / Khả năng → We might have delayed the launch. / Chất vấn → What would you have done?"),("Nhượng bộ có giới hạn","Dùng although để công nhận bằng chứng trái chiều trước khi nêu kết luận.","Thừa nhận → The sample is small. / Nêu giá trị → The pattern is consistent. / Kết hợp → Although the sample is small, the pattern is consistent.")],
"C1":[("Giới hạn phạm vi kết luận","Dùng to the extent that để nói rõ kết luận đúng đến đâu.","Đặt giới hạn → This holds to the extent that costs are stable. / Nêu ngoại lệ → The estimate excludes training. / Thu hẹp → It applies only to the pilot."),("Đảo ngữ với only after","Sau only after ở đầu câu, đảo trợ động từ trong mệnh đề chính.","Trật tự thường → We understood it after the review. / Nhấn điều kiện → Only after the review did we understand it. / Hướng tới tương lai → Only then can we decide."),("Đánh giá mức chắc chắn","Dùng appears to hoặc may để giữ mức chắc chắn tương xứng với bằng chứng.","Quan sát → The rate fell. / Suy luận → The change may have helped. / Giới hạn → We cannot yet rule out seasonal demand.")]
}
grammar_english = {
    "PRE_A1": [
        "What questions. Use what + am, is or are to ask for information.",
        "Introducing people and things. Use I am, this is and it is.",
        "Yes/no questions with be. Put am, is or are before the subject."
    ],
    "A1": [
        "Present simple. Add -s or -es with he or she in affirmative sentences. Use the base form after does.",
        "There is / there are. Use there is with a singular noun and there are with a plural noun.",
        "Past simple questions. Use did + subject + base verb."
    ],
    "A2": [
        "Polite requests. Use Could I or Could you followed by the base verb.",
        "Comparing options. Use a comparative form and than when you name both options.",
        "Past continuous. Use was/were + -ing for the background action."
    ],
    "B1": [
        "Reason and result. Introduce a reason with because and a result with so.",
        "Hypothetical situations. Use if + past simple, then would or could + base verb.",
        "Past perfect. Use had + past participle to make an earlier past event clear."
    ],
    "B2": [
        "Conditions. Use provided that to introduce a condition for an agreement or action.",
        "Past counterfactuals. Use if + past perfect and would have + past participle.",
        "Concession. Use although to acknowledge a point before you state your own conclusion."
    ],
    "C1": [
        "Limiting a claim. Use to the extent that to specify how far a claim applies.",
        "Inversion after only after. When only after comes first, invert the subject and auxiliary in the main clause.",
        "Calibrating certainty. Use may or appears to when the evidence supports a tentative claim."
    ],
}
writing_tasks = [
    "Write one short reply for the new situation.",
    "Write two or three sentences for the new situation. End with a question.",
    "Write a short message of three to five sentences. Include a request or response and confirm a key detail.",
    "Write a paragraph of 60–90 words. Link a reason to a concrete example and an outcome.",
    "Write a 100–140 word message comparing two options. Make a recommendation and address one drawback.",
    "Write a 140–180 word response for an informed reader. Qualify your claim, address an objection and state what evidence would change your view.",
]
reading_tasks = [
    "Read A's question. Find and copy the words in B's reply that answer it.",
    "Read A's question and B's reply. Underline the key detail and explain it in your own words.",
    "Read the two turns around the reply. Identify what B agrees to, asks for or clarifies. Quote the words that show it.",
    "Identify what the exchange is about. Quote one useful detail and explain how it supports your reading.",
    "Identify the speakers' positions. Quote a phrase that shows agreement, a concern or a condition.",
    "Separate what B states from what you infer. Cite the wording and say how certain your inference is.",
]
writing_checks = [
    "Check the capital letter, spelling and final punctuation.",
    "Check the verb form, word order and question mark.",
    "Check that the request is clear and the detail is consistent.",
    "Check that your example supports your reason and your conclusion follows.",
    "Check that the comparison is fair and your recommendation follows from it.",
    "Check that the strength of your conclusion matches the evidence and that your condition is testable.",
]
extra_examples = {
    "PRE_A1-01": "My name is VyVy.",
    "PRE_A1-07": "The cat is in this room.",
    "A2-06": "We took a boat across the river.",
    "A2-10": "What time is my appointment?",
    "A2-11": "Could you call me back after lunch?",
    "A2-13": "It was kind of her to help the new student.",
    "A2-14": "This bag is light enough to carry all day.",
    "A2-16": "My uncle works on a farm near the village.",
    "B1-02": "Tell me about a problem you helped solve at work.",
    "B1-04": "Checking the address is the first step.",
    "B1-12": "Moving online is a practical choice for some teams.",
    "B1-13": "Cycling can reduce the cost of getting to work.",
    "B1-15": "I finished the most urgent task first.",
    "B1-18": "My goal is to lead a small team next year.",
    "B1-19": "I try to use each new word in a real conversation.",
    "B2-01": "The export is outside the scope of this release.",
    "B2-04": "We treated the risk of data loss as a priority.",
    "B2-05": "The duplicate entry was a symptom of the problem, but its cause was still unclear.",
    "B2-10": "Could you chair the meeting and keep track of the decisions?",
    "B2-12": "The rate of incomplete handovers fell after we introduced the checklist.",
    "B2-14": "Rank the requests by urgency and explain your criteria.",
    "B2-16": "Grant access only to the people who need the individual records.",
    "B2-17": "A reviewer should judge disputed cases against the published criteria.",
    "B2-18": "Make sure every automated rule has a clear exception process.",
    "B2-22": "Check the original source before quoting the headline.",
    "B2-25": "The first phase will cover a small group of users.",
    "C1-01": "Compare several years of data before interpreting the decline as a long-term trend.",
    "C1-02": "Transparent criteria can help rebuild trust in the decision-making process.",
    "C1-04": "State each verified fact separately from any working assumption.",
    "C1-05": "A more representative sample would improve the study's external validity.",
    "C1-06": "The data support a narrower claim than the report makes.",
    "C1-07": "The council could fund a pilot before making a permanent commitment.",
    "C1-08": "Trade restrictions may affect smaller suppliers disproportionately.",
    "C1-09": "An independent review could reveal bias in the selection process.",
    "C1-11": "Learning to evaluate uncertain outputs is a transferable skill.",
    "C1-12": "Set an upper bound on the time a request can spend in the queue.",
    "C1-14": "The same field has different definitions across the two systems.",
    "C1-17": "Clarify the meaning of each term before finalising the agreement.",
    "C1-19": "The revised proposal reflects a view shared by both teams.",
    "C1-20": "We should test whether the approach will scale before recommending expansion.",
}
with (ROOT/"01_ROADMAP/DAILY_INDEX_1080.csv").open(encoding="utf-8-sig", newline="") as f:
    days = list(csv.DictReader(f))
durations = ["15–30 giây", "30–90 giây", "1–3 phút", "3–5 phút", "5–8 phút", "8–10 phút"]
criteria = ["nói đúng tên hoặc từ khóa, rồi hỏi lại một câu", "nói hai câu nối ý và một câu hỏi", "hoàn tất trao đổi và xác nhận chi tiết", "kể lý do, ví dụ và kết quả", "so sánh hai lựa chọn và trả lời phản biện", "nêu giả định, giới hạn bằng chứng và điều kiện đổi kết luận"]
variants = [
    ("Mở lời","Bắt đầu từ tình huống, không đọc câu hỏi. Để người nghe tự xác định điều bạn cần."),
    ("Làm rõ","Người nghe chỉ nhắc lại được một nửa thông tin. Hỏi phần còn thiếu rồi xác nhận."),
    ("Đối chiếu","Hai người nhớ khác nhau một chi tiết. Dùng câu hỏi ngắn để tìm ra điểm khác."),
    ("Chốt ý","Tóm tắt điều hai vai đã thống nhất rồi mời đối phương sửa nếu cần.")
]
methods = {
    "Khởi động": "Đọc một lượt, che mẫu, kể lại ý chính và tạo năm câu thay đổi người, nơi, thời gian hoặc chi tiết.",
    "Phát âm": "Viết mười cụm từ hội thoại và các câu biến đổi, chia thành nhóm hơi. Đặt sáu câu hỏi, nhấn đúng từ chứa thông tin mới.",
    "Hỏi đáp": "Giữ hội thoại trong sáu đến mười lượt. Mỗi câu tiếp theo phải dựa vào một chi tiết vừa nghe.",
    "Hội thoại": "Diễn hai lượt. Lượt thứ hai đổi vai và thay một dữ kiện để người kia phải hỏi lại.",
    "Review": "Úp thẻ. Dùng một câu đã học ở buổi trước và một câu trong chủ đề này. Chỉ mở lại mẫu sau lượt tự kiểm.",
    "Biến đổi": "Đổi một điều kiện của tình huống, giải thích điều gì phải thay đổi trong lời đáp và tự sửa một câu.",
    "Nói tự do": "Chỉ giữ ba từ khóa. Nói một lượt liền mạch rồi tóm tắt thông điệp trong một câu."
}
first_day = {}
seen_focus = defaultdict(int)
def make(n, row):
    key, lv = row["topic_id"], row["level"]
    i = levels.index(lv)
    offset = n - first_day.setdefault(key, n)
    cases = situations[key]
    scene = cases[offset % len(cases)]
    model = scenario_lines[key][offset % len(cases)]
    mode, move = variants[offset // len(cases)]
    focus = row["focus"]
    seen_focus[key,focus] += 1
    approach = next(v for k,v in methods.items() if focus.startswith(k))
    goal = f"{scene} · {mode.lower()}"
    turn1, vi1, turn2, vi2 = starter[str(n)] if n <= 9 else dialogues[key]
    turn3, vi3 = followups[key]
    turn4, vi4, word, sound, meaning = extension[key]
    if n <= 9:
        turn3, vi3, turn4, vi4 = [
          ("How do you spell VyVy?","VyVy đánh vần thế nào?","V-Y-V-Y.","V-Y-V-Y."),
          ("Is the last letter Y?","Chữ cuối là Y à?","Yes. V-Y-V-Y.","Đúng. V-Y-V-Y."),
          ("Can you say the letter again?","Bạn nhắc lại chữ đó được không?","B. Book starts with B.","B. Từ book bắt đầu bằng chữ B."),
          ("How do you spell Nicolas?","Bạn đánh vần Nicolas thế nào?","N-I-C-O-L-A-S.","N-I-C-O-L-A-S."),
          ("Is that V-Y-V-Y?","Có phải V-Y-V-Y không?","Yes, that's right.","Vâng, đúng rồi."),
          ("N, not V?","Là N chứ không phải V à?","That's right. Nicolas.","Đúng vậy. Nicolas."),
          ("Can I write VyVy on your card?","Mình ghi VyVy lên thẻ nhé?","Yes, please.","Vâng, nhờ bạn."),
          ("Is this badge yours?","Thẻ này của bạn à?","Yes. It says VyVy.","Vâng. Trên đó ghi VyVy."),
          ("Nice to meet you, Nicolas. Where are you from?","Rất vui được gặp Nicolas. Bạn đến từ đâu?","I'm from Hue.","Mình đến từ Huế.")
        ][n-1]
    # Rotate the starting role, cue and output, even on consecutive days with the same roadmap focus.
    lines = [(turn1,vi1,turn2,vi2),(turn3,vi3,turn4,vi4)]
    ask, askvi, answer, ansvi = lines[offset % 2]
    grammar_index = offset % len(grammar[lv])
    if n == 222:
        scene, model = "Tả bạn đứng bên trái", "My friend is on the left."
        goal = f"{scene} · {mode.lower()}"
        grammar_index = 1
    g, explanation, examples = grammar[lv][grammar_index]
    lex = [(p[0], ipa[i][j], p[1], p[2]) for j,p in enumerate(phrases[lv])] + extra[i]
    selected = lex[4 if n == 222 else offset % len(lex)]
    example = next((t for t in (turn1,turn2,turn3,turn4) if re.search(r"\b"+re.escape(word)+r"\b", t, re.I)), None)
    if not example:
        example = extra_examples[key]
    vocab = [(word,sound,meaning,example),*lex]
    duration = durations[i]
    meta = {"id":row["day"],"day":n,"level":lv,"topic_id":key,"topic":row["topic"],"kind":"review" if focus.startswith("Review") else "practice","focus":focus,"goal":goal,"new_chunks":[] if focus.startswith("Review") else [word,selected[0]],"review_chunks":[x[0] for x in lex],"grammar_focus":g,"pronunciation_focus":word,"primary_output":row["deliverable"],"minutes_short":60,"minutes_full":120}
    front = "\n".join(f"{k}: {json.dumps(v,ensure_ascii=False)}" for k,v in meta.items())
    body = []
    def section(title, *pars):
        body.extend(["## "+title, *pars])
    pair = offset % 2
    listen_target = "first reply" if pair == 0 else "last reply"
    speaking = [
        "Say B's reply. Change a name, number or other detail.",
        "Answer as B using your own information. Ask a short follow-up question.",
        "Act out both roles. Change one detail and confirm what the other person meant.",
        "Answer in your own words. Give a reason or example, then ask a follow-up question.",
        "State your response and give a reason. Ask the other speaker to clarify a concern or condition.",
        "Respond in a suitable register. Test an assumption or qualify a claim, then invite a response.",
    ][i]
    section("Mục tiêu đo được",
            "### Listen & Speak",
            f"1. Hide the transcript. Listen once for the situation, then listen again to the {listen_target}. Say one detail you hear.\n2. Pause after A. {speaking}",
            f"> {answer}",
            "### Read & Write",
            f"1. {('Read turns 1 and 2.' if pair == 0 else 'Read turns 3 and 4.')} {reading_tasks[i]}\n2. {writing_tasks[i]} " + [
                "Reuse a phrase from the dialogue where it fits and add a detail of your own.",
                "Write a follow-up that asks for a detail the dialogue leaves unclear.",
                "Change one fact from the dialogue and adjust your response to match it.",
                "Write a closing message that confirms the next step or explains what is still open.",
            ][offset // len(cases)] + f"\n3. {writing_checks[i]}",
            f"> {model}",
            f"### Vietnamese help",
            f"Nghe khi ẩn hội thoại, tìm chi tiết trong lời B và tự đáp. Đọc lại để tìm căn cứ, rồi viết và sửa câu theo tình huống “{scene}”.")
    last = days[max(0,n-2)]
    warm = dialogues[last["topic_id"]][0] if n != 1 else "Hello! What's your name?"
    section("Khởi động",f"1. Không nhìn mẫu, trả lời: {warm}\n2. Bạn sẽ hỏi gì để người nghe cung cấp thông tin sau: “{askvi}”?\n3. Nhắc lại một cụm quen thuộc. Dùng nó để bắt đầu tình huống “{scene}”.")
    section("Từ và cụm từ", "Read the example first. Say the word, then use it in your own sentence.",
            "| Từ hoặc cụm | IPA | Nghĩa | Ví dụ | Mục đích |\n|---|---|---|---|---|\n"+"\n".join(f"| {e} | /{ph}/ | {v} | {ex} | {'Trọng tâm' if e in (word,selected[0]) else 'Ôn'} |" for e,ph,v,ex in vocab))
    section("Cấu trúc và ngữ pháp", grammar_english[lv][grammar_index],
            "\n".join("- "+s.split(" → ", 1)[1] for s in examples.split(" / ")),
            "Use one of these patterns in a new example.",
            "### Vietnamese help", g+". "+explanation)
    section("Phát âm", f"Target: {word} /{sound}/. Say it alone, then say it in a sentence: “{example}”",
            "The mark ˈ comes before the stressed syllable. Say the phrase slowly once, then at a natural pace.")
    section("Hội thoại Anh–Việt",f"- A: {turn1} — {vi1}\n- B: {turn2} — {vi2}\n- A: {turn3} — {vi3}\n- B: {turn4} — {vi4}",
            "Listen once for the situation, then replay for details.")
    section("Shadowing theo cụm",f"1. Replay the dialogue. Notice how each speaker groups words.\n2. Pause and repeat after each speaker: {ask} / {answer}\n3. Hide the transcript, replay and try to keep up with the speaker.")
    drills=[(ask,answer),(f"Hỏi bằng tiếng Anh: {askvi}",ask),(f"Diễn đạt lại: {ansvi}",answer),(turn3,turn4),(f"Dùng cụm có nghĩa “{selected[2]}” trong một câu.",selected[3]),(f"Bạn hỏi nghĩa của từ {word} thế nào?", f'What does “{word}” mean?'),(f"Người nghe bỏ lỡ chi tiết. Bạn xin họ nhắc lại thế nào?","Could you say that again, please?"),(f"{scene}: kết thúc lượt nói và mời người nghe xác nhận.", "Is that right?" if i<3 else "Does that match your understanding?")]
    drills[3] = (f"Bạn là A. Hỏi tiếp theo gợi ý: {vi1 if offset%2 else vi3}", turn1 if offset%2 else turn3)
    section("Luyện phản xạ", "Give your answer before opening the model reply.", "\n".join(f"{j}. {cue}" for j,(cue,hint) in enumerate(drills,1)), "### Gợi ý đối chiếu", "\n".join(f"{j}. {hint}" for j,(cue,hint) in enumerate(drills,1)))
    next_scene = "Đổi vai người xem ảnh" if n == 222 else cases[(offset+1)%len(cases)]
    next_model = "Which one is your sister?" if n == 222 else scenario_lines[key][(offset+1)%len(cases)]
    section("Role-play A và B",f"A begins: “{ask}” B responds with different information. A checks one detail with a follow-up question.",f"Swap roles and try the next situation: {next_scene}. {move}")
    section("Thử thách nói độc lập",f"{goal}. {approach}", f"Thời lượng: {duration}. Dàn ý: mở đầu bằng nhu cầu của bạn → cung cấp chi tiết hoặc lý do → hỏi lại → kết thúc. Che hội thoại. {criteria[i].capitalize()}.",
            "### Câu mẫu cho tình huống",model,
            f"Try the next situation ({next_scene}). Model opening: {next_model}")
    section("Ghi âm và tự sửa","Dùng máy ghi âm riêng nếu muốn lưu âm thanh, hoặc chép lại lượt nói vào Sổ tay. Nghe lại hoặc đọc bản chép và kiểm tra năm điểm: rõ ý, nhịp ngắt, dùng đúng từ, cấu trúc câu, phản hồi đúng câu hỏi.",f"Ghi tối đa ba chỗ cần sửa theo dạng câu đã nói → câu mới → lý do. Nói lại cả lượt với trọng tâm “{word}”.")
    for t,s in [(60,[5,10,10,15,15,5]),(120,[10,20,20,30,30,10])]:
        section(f"Lịch {t} phút","\n".join(f"- {v} phút — {step}" for v,step in zip(s,[
            "Review a useful phrase", "Listen for the main idea and a detail",
            "Read for evidence and review the language", "Speak in a new situation",
            "Write, reread and revise", "Check what you can do independently"])))
    section("Ôn cách quãng",f"- Sau 1 ngày: nhớ từ {word} khi nhìn nghĩa “{meaning}”.\n- Sau 3 ngày: hỏi “{ask}” không đọc mẫu.\n- Sau 7 ngày: diễn lại tình huống “{scene}” với chi tiết khác.\n- Sau 14 ngày: dùng “{selected[0]}” trong chủ đề mới.\n- Sau 30 ngày: nói lại, so với ghi chú buổi đầu.")
    section("Tự đánh giá","Score each skill from 0 to 2. Give yourself 0 for not yet, 1 with help or 2 on your own.",
            "- Listening: I understood the situation and heard a key detail.\n- Speaking: My reply made sense in the situation.\n- Reading: I found words that justify my answer.\n- Writing: I wrote a clear response and revised it.")
    section("Lời nhắc cho đối tác hội thoại",f"Đóng vai đối tác học nói tiếng Anh trình độ {lv.replace('_','-')}. Tình huống của chúng ta là “{scene}”. Hỏi tôi từng câu bằng tiếng Anh rồi đợi tôi trả lời. Dựa vào nội dung tôi vừa nói để hỏi tiếp. Sau lượt thứ tư, sửa tối đa hai lỗi bằng tiếng Việt và cho tôi nói lại.")
    section("Checklist hoàn thành","- [ ] I listened for a detail and gave a spoken reply.\n- [ ] I found evidence in the dialogue.\n- [ ] I wrote and revised a reply.")
    return "---\n"+front+"\n---\n\n# "+goal+"\n\n"+"\n\n".join(body)+"\n"

if __name__ == "__main__":
    for n,row in enumerate(days,1):
        content = make(n,row)
        dest = BOOK/row["level"]/(row["day"]+".md")
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            dest.write_text(content,encoding="utf8")
