import discord
import os
import random
import datetime
from discord.ext import commands
from discord.ui import Button, View, Select
from keep_alive import keep_alive

# ---------------------------------------------------------
# 【設定エリア】
# ★GitHubに上げるときは os.getenv の方を使います
# TOKEN = os.getenv("DISCORD_TOKEN")
# TOKEN = "MTQ2Mj..."  ←念のためコメントアウトして残しておくか、消してもOK
TOKEN = os.getenv("DISCORD_TOKEN")
# ---------------------------------------------------------

# ボットの設定
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} が起動しました！準備完了です。')
    try:
        await bot.tree.sync()
    except Exception as e:
        print(e)

# --- データ：タイプ一覧 ---
MBTI_TYPES = [
    "ISTJ", "ISFJ", "INFJ", "INTJ", "ISTP", "ISFP", "INFP", "INTP",
    "ESTP", "ESFP", "ENFP", "ENTP", "ESTJ", "ESFJ", "ENFJ", "ENTJ"
]

# --- データ：ミッション（増量版） ---
MISSIONS = {
    "I": [
        "今日は1人の時間を大切に。", "好きな音楽を聴いてリラックス。", "無理な付き合いは断ってOK！",
        "スマホを置いて5分だけ瞑想してみよう。", "読みかけの本を1ページ進めてみて。", "自分へのご褒美デザートを買おう。",
        "お気に入りの入浴剤で長風呂しよう。", "窓の外を眺めてぼーっとする時間を作ろう。", "今日は「聞き役」に徹すると吉。",
        "寝る前のスマホを控えて快眠しよう。"
    ],
    "E": [
        "誰かに自分から挨拶しよう。", "友人をランチに誘ってみて。", "新しいコミュニティを覗いてみよう。",
        "SNSでポジティブな発信をしてみよう。", "気になっていたお店に誰かを誘ってみて。", "困っている人がいたら声をかけてみよう。",
        "今日はいつもより大きな声で返事を！", "久しぶりの友人に連絡をとってみよう。", "チームワークを意識して動こう。",
        "周りの人を褒めてみよう。"
    ],
    "N": [
        "空想にふける時間を5分作ろう。", "未来の計画を立ててみて。", "本や映画からインスピレーションを得よう。",
        "「もしも宝くじが当たったら」を妄想して。", "新しい趣味の動画を探してみよう。", "普段通らない道を歩いて発見を楽しもう。",
        "抽象的なアートや写真を見てみよう。", "自分の夢をノートに書き出してみて。", "常識にとらわれない発想を大切に。",
        "宇宙や星の画像を見て視点を広げよう。"
    ],
    "S": [
        "美味しいおやつを食べよう。", "部屋の換気をして気分転換。", "五感を満たす入浴剤を使ってみて。",
        "部屋の片隅を整理整頓してみよう。", "肌触りの良い服を選んで着よう。", "旬の食材を使った料理を食べよう。",
        "深呼吸をして「今の空気」を感じて。", "具体的な数字で目標を立ててみよう。", "マッサージやストレッチで体をほぐして。",
        "花や観葉植物を愛でよう。"
    ],
    "T": [
        "タスクリストを整理しよう。", "感情論より事実を重視してみて。", "新しい知識を1つ学ぼう。",
        "効率の良いショートカットキーを覚えよう。", "ニュース記事を読んで世の中を知ろう。", "「なぜ？」を3回繰り返して深掘りしよう。",
        "無駄な出費がないか家計簿チェック。", "論理的な説明を心がけてみよう。", "家電やガジェットのメンテナンスを。",
        "冷静な判断が周りを助ける日。"
    ],
    "F": [
        "誰かに「ありがとう」を伝えよう。", "自分の気持ちを日記に書いてみて。", "推しの画像を眺めて癒やされよう。",
        "誰かの良いところを言葉にして伝えて。", "動物の動画で癒やされよう。", "寄付やボランティアに関心を持ってみて。",
        "自分の「好き」を周りに語ってみよう。", "昔のアルバムを見返して思い出に浸ろう。", "自分自身を優しくハグする気持ちで。",
        "感情表現を豊かに、笑顔を意識して。"
    ],
    "J": [
        "予定通りに行動できたら自分を褒めて。", "机の上をピカピカに整理整頓。", "早寝早起きを意識してみよう。",
        "明日のTODOリストを夜のうちに作ろう。", "約束の時間の5分前行動を。", "ルールやマナーをしっかり守ろう。",
        "決断を先延ばしにせず、即決してみて。", "カレンダーの予定を整理しよう。", "目標までのステップを確認しよう。",
        "伝統や定番の良さを再確認する日。"
    ],
    "P": [
        "寄り道を楽しんでみよう。", "計画変更をポジティブに捉えて。", "直感に従って行動してみて！",
        "やったことのないガチャガチャを回してみる。", "予定になかった店に入ってみよう。", "締め切りギリギリのスリルを楽しむ（ほどほどに）。",
        "「なんとかなるさ」と口に出してみる。", "新しいジャンルの音楽を聴いてみて。", "変化を楽しむ余裕を持とう。",
        "面白いアイデアが降ってくるかも！メモの用意を。"
    ]
}

# --- データ：ラッキーカラー（増量版） ---
LUCKY_COLORS = [
    "レッド", "ブルー", "グリーン", "イエロー", "パープル", "ピンク", "オレンジ", 
    "ブラック", "ホワイト", "ゴールド", "シルバー", "パステルピンク", "ミントグリーン",
    "水玉模様", "チェック柄", "ネオンカラー", "透明なもの", "レインボー"
]

# --- 機能1: 毎日の運勢 (/daily) ---
class MBTISelect(Select):
    def __init__(self):
        options = [discord.SelectOption(label=t) for t in MBTI_TYPES]
        super().__init__(placeholder="あなたのタイプを選んでください", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        user_type = self.values[0]
        
        # 日本時間の0時基準で日付を取得（どこで動かしてもJST0時切り替え）
        jst = datetime.timezone(datetime.timedelta(hours=9), 'JST')
        today = datetime.datetime.now(jst).strftime("%Y%m%d")
        
        # 日付とユーザーIDで乱数を固定
        seed_val = f"{today}-{interaction.user.id}"
        random.seed(seed_val)

        # 占い要素の決定
        lucky_point = random.randint(1, 100)
        stars = "⭐" * random.randint(1, 5)
        lucky_partner = random.choice(MBTI_TYPES)
        lucky_color = random.choice(LUCKY_COLORS)
        
        # ミッション
        char_choice = random.choice(list(user_type))
        mission = random.choice(MISSIONS.get(char_choice, ["今日はゆっくり休もう！"]))

        # ★変更点：名前とアイコン入りで、チャットのみんなに見えるように送信
        embed = discord.Embed(title=f"🔮 {user_type} の運勢", color=discord.Color.gold())
        
        # 左上に「〇〇さんの運勢」とアイコンを表示
        embed.set_author(name=f"{interaction.user.display_name} さんの今日の運勢", icon_url=interaction.user.display_avatar.url)
        embed.set_thumbnail(url=interaction.user.display_avatar.url)

        embed.add_field(name="今日のパワー", value=f"**{lucky_point} / 100** 点", inline=False)
        embed.add_field(name="総合運", value=stars, inline=True)
        embed.add_field(name="今日の相棒", value=f"**{lucky_partner}** さん", inline=True)
        embed.add_field(name="ラッキーカラー", value=lucky_color, inline=True)
        embed.add_field(name="💡 今日の一言ミッション", value=f"「{mission}」", inline=False)
        embed.set_footer(text="毎日0時(日本時間)に更新されます")

        # 結果を「公開メッセージ」として送信
        await interaction.channel.send(embed=embed)
        
        # 自分だけに見えているメニューは「完了」に変える
        await interaction.response.edit_message(content="占いが完了しました！下に結果が出ています⤵", view=None, embed=None)

@bot.tree.command(name="daily", description="今日の運勢とミッションを占います")
async def daily(interaction: discord.Interaction):
    view = View()
    view.add_item(MBTISelect())
    # メニュー自体は自分だけに表示（ephemeral=True）して、チャットを汚さない
    await interaction.response.send_message(f"{interaction.user.mention} さんのタイプを選んでください：", view=view, ephemeral=True)

# --- 機能2: 簡易診断 (/check) ---
QUESTIONS = [
    {"q": "休日の過ごし方は？", "opts": [("みんなと外出 (E)", "E"), ("家でゆっくり (I)", "I")]},
    {"q": "物事の考え方は？", "opts": [("現実・事実 (S)", "S"), ("理想・未来 (N)", "N")]},
    {"q": "判断の基準は？", "opts": [("論理・公平 (T)", "T"), ("感情・調和 (F)", "F")]},
    {"q": "行動のパターンは？", "opts": [("計画通り (J)", "J"), ("柔軟に (P)", "P")]}
]

class DiagnosisView(View):
    def __init__(self, step=0, result=""):
        super().__init__()
        self.step = step
        self.result = result
        q = QUESTIONS[step]
        for label, val in q["opts"]:
            btn = Button(label=label, style=discord.ButtonStyle.primary)
            btn.callback = self.create_callback(val)
            self.add_item(btn)

    def create_callback(self, val):
        async def callback(interaction: discord.Interaction):
            new_res = self.result + val
            if self.step + 1 < 4:
                await interaction.response.edit_message(
                    embed=discord.Embed(title=QUESTIONS[self.step+1]["q"], color=discord.Color.green()),
                    view=DiagnosisView(self.step+1, new_res)
                )
            else:
                await interaction.response.edit_message(
                    embed=discord.Embed(
                        title="診断結果",
                        description=f"あなたは **{new_res}** です！\n`/daily` で今日の運勢を見てみよう！",
                        color=discord.Color.gold()
                    ),
                    view=None
                )
        return callback

@bot.tree.command(name="check", description="4問でMBTIタイプを診断します")
async def check(interaction: discord.Interaction):
    await interaction.response.send_message(embed=discord.Embed(title=QUESTIONS[0]["q"], color=discord.Color.green()), view=DiagnosisView(), ephemeral=True)

# --- 起動処理 ---
keep_alive()
if TOKEN:
    bot.run(TOKEN)
else:
    print("トークンが設定されていません")