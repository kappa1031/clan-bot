# コマンド「選択範囲から手動折りたたみ範囲を作成する」
# (Create Folding Range from Selection)
# ショートカットキー：Ctrl+[K] Ctrl+[,]

# コマンド「手動折りたたみ範囲を削除する」
# (Remove Manual Folding Ranges)
# ショートカットキー：Ctrl+[K] Ctrl+[.]

import discord
from discord.ext import commands
import asyncio
import random
import os
# import psycopg2
# from urllib.parse import urlparse

# 環境変数からトークンを取得
TOKEN = os.getenv("DISCORD_TOKEN")

# Botの設定
intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # メンバー情報を取得するために必要
intents.voice_states = True  # VCのメンバーを取得するために必要
intents.reactions = True
bot = commands.Bot(command_prefix='!', intents=intents)



@bot.event
async def on_ready():
    print("起動完了")


# /////////////////////////////////////janken-bot////////////////////////////////////
# 1273996812125995068: じゃんけんチャンネルのチャンネルID
# 絵文字マッピング

emoji_mapping = {
    'gu-': ':fist:',
    'pa-': ':hand_splayed:',
    'choki': ':v:'
}

@bot.event
async def on_ready():
    print("起動完了")

# ゲーム状態を保持する辞書
game_state = {
    "king": None,  # 王様の手
    "players": {}  # 他の参加者
}

# 普通のじゃんけん(king_flg = 0), 王様じゃんけん(king_flg = 1)
king_flg = 0

# リセット用のコマンド
@bot.command()
async def resetj(ctx):
    global game_state, king_flg
    game_state = {"king": None, "players": {}}
    king_flg = 0
    await ctx.send("ゲーム状態がリセットされました。")

# 手の選択をDMで行う
@bot.command()
async def hand(ctx, hand: str):
    global game_state
    valid_hands = ['gu-', 'pa-', 'choki']
    if hand.lower() not in valid_hands:
        await ctx.author.send("無効な手です。グー(gu-)、パー(pa-)、チョキ(choki) のいずれかを選んでください。")
        return

    user_id = ctx.author.id
    # 王様ならエラー
    if game_state["king"] and user_id in game_state["king"]:
        await ctx.author.send("あなたは王様なので、すでに手を決めています。")
        return
    
    game_state["players"][user_id] = hand.lower()  # 参加者を登録
    hand_emoji = emoji_mapping.get(hand, '')
    await ctx.author.send(f'あなたは「{hand_emoji}」を選びました。')
    channel = bot.get_channel(1273996812125995068)  # チャンネルIDを指定
    await channel.send(f'{ctx.author.mention} が手を選択しました。')

# 王様を設定するコマンド
@bot.command()
async def king(ctx, king_hand: str):
    global king_flg, game_state
    valid_hands = ['gu-', 'pa-', 'choki']
    if king_hand.lower() not in valid_hands:
        await ctx.author.send("無効な手です。グー(gu-)、パー(pa-)、チョキ(choki) のいずれかを選んでください。")
        return

    king_flg = 1  # 王様じゃんけんモードON
    game_state["king"] = {ctx.author.id: king_hand.lower()}  # 王様を登録
    hand_emoji = emoji_mapping.get(king_hand, '')

    await ctx.author.send(f'あなたは「{hand_emoji}」を選びました。')

    channel = bot.get_channel(1273996812125995068)  # チャンネルIDを指定
    await channel.send(f'{ctx.author.mention} が王様になりました！')


# 結果を表示するコマンド（3人以上対応）
@bot.command()
async def result(ctx):
    global game_state, king_flg
    channel = bot.get_channel(1273996812125995068)  # チャンネルIDを指定

    # 普通のじゃんけん
    if king_flg == 0:
        if len(game_state) < 2:
            await channel.send('参加者が不足しています。')
            return
        
        # 手の集計
        hands_count = {'gu-': 0, 'pa-': 0, 'choki': 0}
        for hand in game_state["players"].values():
            hands_count[hand] += 1

        # 勝敗のロジック
        if len(set(game_state["players"].values())) == 1:
            result_message = "**結果**：__あいこ__"
        elif hands_count['gu-'] > 0 and hands_count['choki'] > 0 and hands_count['pa-'] == 0:
            winners = [user_id for user_id, hand in game_state["players"].items() if hand == 'gu-']
            result_message = f"**結果**：{', '.join([channel.guild.get_member(user).mention for user in winners])} の__勝ち__"
        elif hands_count['choki'] > 0 and hands_count['pa-'] > 0 and hands_count['gu-'] == 0:
            winners = [user_id for user_id, hand in game_state["players"].items() if hand == 'choki']
            result_message = f"**結果**：{', '.join([channel.guild.get_member(user).mention for user in winners])} の__勝ち__"
        elif hands_count['pa-'] > 0 and hands_count['gu-'] > 0 and hands_count['choki'] == 0:
            winners = [user_id for user_id, hand in game_state["players"].items() if hand == 'pa-']
            result_message = f"**結果**：{', '.join([channel.guild.get_member(user).mention for user in winners])} の__勝ち__"
        else:
            result_message = "**結果**：__あいこ__"

        # 各プレイヤーの手を表示
        for user_id, hand in game_state["players"].items():
            member = channel.guild.get_member(user_id)
            hand_emoji = emoji_mapping.get(hand, '')
            await channel.send(f'{member.mention} の手: {hand_emoji}')

        await channel.send(f'＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝')
        await channel.send(result_message)

        # ゲーム状態をリセット
        game_state = {"king": None, "players": {}}
        king_flg = 0
    

    # 王様じゃんけん
    elif king_flg == 1:
        if not game_state["king"] or len(game_state["players"]) == 0:
            await channel.send('王様か参加者が不足しています。')
            return

        king_id, king_hand = list(game_state["king"].items())[0]

        winners = []
        for user_id, player_hand in game_state["players"].items():
            if (king_hand == 'gu-' and player_hand == 'pa-') or \
               (king_hand == 'pa-' and player_hand == 'choki') or \
               (king_hand == 'choki' and player_hand == 'gu-'):
                winners.append(user_id)

        king_mention = channel.guild.get_member(king_id).mention
        if not winners:
            result_message = f"**結果**：__勝者無し__"
        else:
            result_message = f"**結果**：{', '.join([channel.guild.get_member(user).mention for user in winners])} の__勝ち__"

        # 王様の手を表示
        if king_flg == 1 and game_state["king"]:
            king_id, king_hand = list(game_state["king"].items())[0]
            king_member = channel.guild.get_member(king_id)
            king_emoji = emoji_mapping.get(king_hand, '')
            await channel.send(f'👑**王様**： {king_member.mention} の手: {king_emoji}')

        # 各プレイヤーの手を表示
        for user_id, hand in game_state["players"].items():
            member = channel.guild.get_member(user_id)
            hand_emoji = emoji_mapping.get(hand, '')
            await channel.send(f'{member.mention} の手: {hand_emoji}')
        
        await channel.send(f'＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝')
        await channel.send(result_message)

        # ゲーム状態をリセット
        game_state = {"king": None, "players": {}}
        king_flg = 0





# ////////////////////////////////////meyasubako-bot////////////////////////////////////
# 852105874523553804: クランのサーバーID, 1281457484308942920: 目安箱チャンネルのチャンネルID, 683136249719947264: kappaのユーザーID 

# 転送先のサーバーとチャンネルのIDを指定
TARGET_GUILD_ID = 852105874523553804  # 転送先サーバーID
TARGET_CHANNEL_ID = 1281457484308942920  # 転送先チャンネルID
NOTIFY_USER_ID = 683136249719947264  # 通知を送るユーザーのID

@bot.command()
async def suggest(ctx, *, message: str):
    """目安箱にメッセージを送るコマンド"""
    target_guild = bot.get_guild(TARGET_GUILD_ID)
    if target_guild is None:
        await ctx.send("転送先のサーバーが見つかりませんでした。")
        return

    target_channel = target_guild.get_channel(TARGET_CHANNEL_ID)
    if target_channel is None:
        await ctx.send("転送先のチャンネルが見つかりませんでした。")
        return
    
    embed = discord.Embed(
            title=f"目安箱のメッセージ",
            color=0x0000ff, # フレーム色指定(今回は緑)
    )

    embed.add_field(name="", value=message)
    await target_channel.send(embed=embed)
    await ctx.author.send("メッセージを送信しました！")
    notify_user = await bot.fetch_user(NOTIFY_USER_ID)
    if notify_user is not None:
        await notify_user.send(embed=embed)

    # 送信者の転送先サーバーでの名前を取得
    member = target_guild.get_member(ctx.author.id)
    if member is None:
        author_name = ctx.author.name  # メンバー情報がない場合は通常のユーザー名を使用
    else:
        author_name = member.display_name  # 転送先サーバーでの名前（ニックネーム）

    # 特定のユーザーに送信者の名前をDMで知らせる
    notify_user = await bot.fetch_user(NOTIFY_USER_ID)
    if notify_user is not None:
        await notify_user.send(f"目安箱にメッセージが送信されました。送信者: {author_name}")



# ////////////////////////////////////reaction-manager-bot////////////////////////////////////

# リマインダーを送信する非同期関数
async def send_reminder(ctx, message_id, day_label):
    try:
        # メッセージを取得するチャンネルとメンバーを取得するチャンネルの設定
        channel_message = bot.get_channel(852107491973005353)   # 人数確認
        channel_members = bot.get_channel(1212045317302653038)  # リマインダー

        # チャンネルが有効かどうかを確認
        if not (isinstance(channel_message, discord.TextChannel) and isinstance(channel_members, discord.TextChannel)):
            await ctx.send("無効なチャンネルIDが指定されています。")
            return

        try:
            # 指定されたメッセージIDでメッセージを取得
            message = await channel_message.fetch_message(message_id)
        except discord.NotFound:
            await ctx.send("指定されたメッセージIDは無効です")
            return
        
        # メッセージのリアクションを取得
        reactions = message.reactions

        all_users = set()
        reacted_users = set()
        sweat_smile_users = set()
        
        # 普通のリアクションの場合
        # sweat_smile_emoji = '😅'

        # カスタム絵文字の場合
        sweat_smile_emoji = discord.PartialEmoji.from_str("<:emoji_32:1339236686592213093>")

        
        # 除外する役職IDを設定
        excluded_role_ids = [1111680668779429991]   # サブ

        # 各リアクションのユーザーを取得
        for reaction in reactions:
            async for user in reaction.users():
                # メンバーオブジェクトに変換 user.roles は無理らしい。userはロール属性を持ってない、memberは持ってる
                member = channel_members.guild.get_member(user.id)
                if member:
                    # ユーザーの役職を確認し、除外対象でない場合のみ追加
                    user_roles = [role.id for role in member.roles]
                    if not any(role_id in excluded_role_ids for role_id in user_roles):
                        reacted_users.add(member)
                        if reaction.emoji == sweat_smile_emoji:
                            sweat_smile_users.add(member)


        """
        music bot → [411916947773587456, 412347257233604609, 412347553141751808, 412347780841865216]
        pro bot → 282859044593598464
        Carl-bot → 235148962103951360
        じゃんけん bot → 1273445625278763061
        リマインダー bot → 1211632179021484053
        ルーレット bot → 1233813224906817636
        出欠確認 bot → 1234201670611894322
        目安箱 bot → 1280408965200744520
        なんでも bot → 1281996580869771304
        2代目なんでもbot → 1301506636665458698
        クラマスさん → 805327317592834068
        """
        # メンバーの取得とフィルタリング
        for member in channel_members.members:
            # 235148962103951360 誰かわからんかったから、除外から消した
            if member.id not in [1301506636665458698, 235148962103951360, 805327317592834068, 1281996580869771304, 1280408965200744520, 1234201670611894322, 1273445625278763061, 1233813224906817636, 411916947773587456, 412347257233604609 ,412347553141751808 ,412347780841865216 ,282859044593598464 ,1211632179021484053] and not any(role.id in excluded_role_ids for role in member.roles):
                all_users.add(member)

        # リアクションしていないユーザーを計算
        not_reacted_users = all_users - reacted_users
        message_link = f"[ここをクリックして人数確認のメッセージへ](https://discord.com/channels/{channel_message.guild.id}/{channel_message.id}/{message.id})"
        
        message_label = 0
        if not_reacted_users or sweat_smile_users:
            if not_reacted_users:
                message_label = 1
                not_reacted_users_message = " ".join([user.mention for user in not_reacted_users])
            if sweat_smile_users:
                message_label = 2
                sweat_smile_users_message = " ".join([user.mention for user in sweat_smile_users])
            if not_reacted_users and sweat_smile_users:
                message_label = 3

        # メッセージの送信
        if day_label != "期限切れ":
            if message_label == 0:
                await ctx.send("全員がリアクションしています\n(*･ω･ﾉﾉﾞ☆ﾊﾟﾁﾊﾟﾁ")
            elif message_label == 1:
                await ctx.send(f"{day_label}が締め切りです。\n以下のメンバーがリアクションしていません\n{not_reacted_users_message}\n{message_link}")
            elif message_label == 2:
                await ctx.send(f"{day_label}が締め切りです。\n以下のメンバーは未定を変えてください\n{sweat_smile_users_message}\n{message_link}")
            elif message_label == 3:
                await ctx.send(f"{day_label}が締め切りです。\n以下のメンバーがリアクションしていません\n{not_reacted_users_message}\n以下のメンバーは未定を変えてください\n{sweat_smile_users_message}\n{message_link}")
        else:
            if message_label == 0:
                await ctx.send("全員がリアクションしています\n(*･ω･ﾉﾉﾞ☆ﾊﾟﾁﾊﾟﾁ")
            elif message_label == 1:
                await ctx.send(f"締め切り過ぎています。\n以下のメンバーがリアクションしていません\n{not_reacted_users_message}\n{message_link}")
            elif message_label == 2:
                    await ctx.send(f"締め切り過ぎています。\n以下のメンバーは未定を変えてください\n{sweat_smile_users_message}\n{message_link}")
            elif message_label == 3:
                await ctx.send(f"締め切り過ぎています。\n以下のメンバーがリアクションしていません\n{not_reacted_users_message}\n以下のメンバーは未定を変えてください\n{sweat_smile_users_message}\n{message_link}")
                
    except (discord.DiscordException, asyncio.TimeoutError):
        await ctx.send('回線状況が悪いです。もう一度お試しください。')

@bot.command()
async def crp3(ctx, message_id: int, *excluded_members: discord.Member):
    await send_reminder(ctx, message_id, "3日後")

@bot.command()
async def crp2(ctx, message_id: int, *excluded_members: discord.Member):
    await send_reminder(ctx, message_id, "2日後")

@bot.command()
async def crp(ctx, message_id: int, *excluded_members: discord.Member):
    await send_reminder(ctx, message_id, "明日")

@bot.command()
async def crt(ctx, message_id: int, *excluded_members: discord.Member):
    await send_reminder(ctx, message_id, "今日")

@bot.command()
async def crex(ctx, message_id: int, *excluded_members: discord.Member):
    await send_reminder(ctx, message_id, "期限切れ")



# ////////////////////////////////////custom-roulette-bot////////////////////////////////////

#14キャラルーレット
@bot.command()
async def cr14(ctx):
    slist14 = ['医師', '弁護士', '泥棒', '庭師', 'マジシャン', '冒険家', '傭兵', '空軍', '祭司', '機械技師', 'オフェンス', '心眼', '調香師', 'カウボーイ', '踊り子', '占い師', '納棺師', '探鉱者', '呪術師', '野人', '曲芸師', '一等航海士', 'バーメイド', 'ポストマン', '墓守', '囚人', '昆虫学者', '画家', 'バッツマン', '玩具職人', '患者', '心理学者', '小説家', '少女', '泣きピエロ', '教授', '骨董商', '作曲家', '記者', 'エンジニア', '応援団', '人形師', '火災調査員', 'レディ・ファウロ', '騎士', '幸運児']
    hlist14 = ['レオ', 'ピエロ', '断罪狩人', 'リッパー', '結魂者', '芸者', '白黒無常', '写真家', 'バルク', 'ハスター', '夢の魔女', '泣き虫', '魔トカゲ', '血の女王', 'ボンボン', 'アン', 'アントニオ', 'ガラテア', 'アンデッド', '破輪', 'グレイス', '蝋人形師', '悪夢', 'キーガン', '隠者', 'イタカ', 'オペラ歌手', 'フールズ・ゴールド', 'アイヴィ', '足萎えの羊', 'フラバルー']
    snumlist = []
    hnumlist = []
    scount = 0
    hcount = 0

    while hcount < 1:
        hran = random.randint(0, 30)
        hnumlist.append(hran)
        hcount += 1

    while scount < 4:
        sran = random.randint(0, 44)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"14ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{slist14[snumlist[0]].ljust(8, '　')}\n{slist14[snumlist[1]].ljust(8, '　')}\n{slist14[snumlist[2]].ljust(8, '　')}\n{slist14[snumlist[3]].ljust(8, '　')}\n```")
    embed.add_field(name="ハンター", value=f"```\n{hlist14[hnumlist[0]]}\n```")
    await ctx.send(embed=embed)



#14キャラルーレット鯖のみ
@bot.command()
async def cr14s(ctx):
    slist14 = ['医師', '弁護士', '泥棒', '庭師', 'マジシャン', '冒険家', '傭兵', '空軍', '祭司', '機械技師', 'オフェンス', '心眼', '調香師', 'カウボーイ', '踊り子', '占い師', '納棺師', '探鉱者', '呪術師', '野人', '曲芸師', '一等航海士', 'バーメイド', 'ポストマン', '墓守', '囚人', '昆虫学者', '画家', 'バッツマン', '玩具職人', '患者', '心理学者', '小説家', '少女', '泣きピエロ', '教授', '骨董商', '作曲家', '記者', 'エンジニア', '応援団', '人形師', '火災調査員', 'レディ・ファウロ', '騎士', '幸運児']
    snumlist = []
    scount = 0
    
    while scount < 4:
        sran = random.randint(0, 44)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"14ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{slist14[snumlist[0]].ljust(8, '　')}\n{slist14[snumlist[1]].ljust(8, '　')}\n{slist14[snumlist[2]].ljust(8, '　')}\n{slist14[snumlist[3]].ljust(8, '　')}\n```")
    await ctx.send(embed=embed)



#14キャラルーレット狩のみ
@bot.command()
async def cr14h(ctx):
    hlist14 = ['レオ', 'ピエロ', '断罪狩人', 'リッパー', '結魂者', '芸者', '白黒無常', '写真家', 'バルク', 'ハスター', '夢の魔女', '泣き虫', '魔トカゲ', '血の女王', 'ボンボン', 'アン', 'アントニオ', 'ガラテア', 'アンデッド', '破輪', 'グレイス', '蝋人形師', '悪夢', 'キーガン', '隠者', 'イタカ', 'オペラ歌手', 'フールズ・ゴールド', 'アイヴィ', '足萎えの羊', 'フラバルー']
    hnumlist = []
    hcount = 0

    while hcount < 1:
        hran = random.randint(0, 30)
        hnumlist.append(hran)
        hcount += 1
    
    embed = discord.Embed(
            title=f"14ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="ハンター", value=f"```\n{hlist14[hnumlist[0]]}\n```")
    await ctx.send(embed=embed)


#28キャラルーレット
@bot.command()
async def cr28(ctx):
    slist28 = ['医師', '弁護士', '泥棒', '庭師', 'マジシャン', '冒険家', '傭兵', '空軍', '祭司', '機械技師', 'オフェンス', '心眼', '調香師', 'カウボーイ', '踊り子', '占い師', '納棺師', '探鉱者', '呪術師', '野人', '曲芸師', '一等航海士', 'バーメイド', 'ポストマン', '墓守', '囚人', '昆虫学者', '画家', 'バッツマン', '玩具職人', '患者', '心理学者', '少女', '泣きピエロ', '教授', '骨董商', '作曲家', '記者', 'エンジニア', '応援団', '人形師', '火災調査員', 'レディ・ファウロ', '騎士', '幸運児']
    hlist28 = ['レオ', 'ピエロ', '断罪狩人', 'リッパー', '結魂者', '芸者', '白黒無常', 'バルク', 'ハスター', '泣き虫', '魔トカゲ', '血の女王', 'ボンボン', 'アン', 'アントニオ', 'ガラテア', '破輪', 'グレイス', '蝋人形師', '悪夢', 'イタカ', 'オペラ歌手', 'フールズ・ゴールド', 'アイヴィ', 'フラバルー']
    snumlist = []
    hnumlist = []
    scount = 0
    hcount = 0

    while hcount < 2:
        hran = random.randint(0, 24)
        if hcount > 0:
            while hnumlist[0] == hran:
                hran = random.randint(0, 24)
        hnumlist.append(hran)
        hcount += 1

    while scount < 8:
        sran = random.randint(0, 44)
        if scount > 0:
            while snumlist[0] == sran:
                sran = random.randint(0, 44)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"28ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
    
    embed.add_field(name="サバイバー", value=f"```\n{slist28[snumlist[0]].ljust(8, '　')} {slist28[snumlist[1]].ljust(8, '　')}\n{slist28[snumlist[2]].ljust(8, '　')} {slist28[snumlist[3]].ljust(8, '　')}\n{slist28[snumlist[4]].ljust(8, '　')} {slist28[snumlist[5]].ljust(8, '　')}\n{slist28[snumlist[6]].ljust(8, '　')} {slist28[snumlist[7]].ljust(8, '　')}\n```")
    embed.add_field(name="ハンター", value=f"```\n{hlist28[hnumlist[0]]}\n{hlist28[hnumlist[1]]}\n```")
    await ctx.send(embed=embed)



#28キャラルーレット鯖のみ
@bot.command()
async def cr28s(ctx):
    slist28 = ['医師', '弁護士', '泥棒', '庭師', 'マジシャン', '冒険家', '傭兵', '空軍', '祭司', '機械技師', 'オフェンス', '心眼', '調香師', 'カウボーイ', '踊り子', '占い師', '納棺師', '探鉱者', '呪術師', '野人', '曲芸師', '一等航海士', 'バーメイド', 'ポストマン', '墓守', '囚人', '昆虫学者', '画家', 'バッツマン', '玩具職人', '患者', '心理学者', '少女', '泣きピエロ', '教授', '骨董商', '作曲家', '記者', 'エンジニア', '応援団', '人形師', '火災調査員', 'レディ・ファウロ', '騎士', '幸運児']
    snumlist = []
    scount = 0

    while scount < 8:
        sran = random.randint(0, 44)
        if scount > 0:
            while snumlist[0] == sran:
                sran = random.randint(0, 44)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"28ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
    
    embed.add_field(name="サバイバー", value=f"```\n{slist28[snumlist[0]].ljust(8, '　')} {slist28[snumlist[1]].ljust(8, '　')}\n{slist28[snumlist[2]].ljust(8, '　')} {slist28[snumlist[3]].ljust(8, '　')}\n{slist28[snumlist[4]].ljust(8, '　')} {slist28[snumlist[5]].ljust(8, '　')}\n{slist28[snumlist[6]].ljust(8, '　')} {slist28[snumlist[7]].ljust(8, '　')}\n```")
    await ctx.send(embed=embed)



#28キャラルーレット狩のみ
@bot.command()
async def cr28h(ctx):
    hlist28 = ['レオ', 'ピエロ', '断罪狩人', 'リッパー', '結魂者', '芸者', '白黒無常', 'バルク', 'ハスター', '泣き虫', '魔トカゲ', '血の女王', 'ボンボン', 'アン', 'アントニオ', 'ガラテア', '破輪', 'グレイス', '蝋人形師', '悪夢', 'イタカ', 'オペラ歌手', 'フールズ・ゴールド', 'アイヴィ', 'フラバルー']
    hnumlist = []
    hcount = 0

    while hcount < 2:
        hran = random.randint(0, 24)
        if hcount > 0:
            while hnumlist[0] == hran:
                hran = random.randint(0, 24)
        hnumlist.append(hran)
        hcount += 1

    embed = discord.Embed(
            title=f"28ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
    
    embed.add_field(name="ハンター", value=f"```\n{hlist28[hnumlist[0]]}\n{hlist28[hnumlist[1]]}\n```")
    await ctx.send(embed=embed)



#14人格ルーレット
@bot.command()
async def pr14(ctx):
    ilist14 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    snumlist = []
    hnumlist = []
    scount = 0
    hcount = 0

    while hcount < 1:
        hran = random.randint(0, 7)
        hnumlist.append(hran)
        hcount += 1

    while scount < 4:
        sran = random.randint(0, 7)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{ilist14[snumlist[0]].ljust(5, '　')}\n{ilist14[snumlist[1]].ljust(5, '　')}\n{ilist14[snumlist[2]].ljust(5, '　')}\n{ilist14[snumlist[3]].ljust(5, '　')}\n```")
    embed.add_field(name="ハンター", value=f"```\n{ilist14[hnumlist[0]]}\n```")
    await ctx.send(embed=embed)



#14人格ルーレット鯖のみ
@bot.command()
async def pr14s(ctx):
    ilist14 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    snumlist = []
    scount = 0

    while scount < 4:
        sran = random.randint(0, 7)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{ilist14[snumlist[0]].ljust(5, '　')}\n{ilist14[snumlist[1]].ljust(5, '　')}\n{ilist14[snumlist[2]].ljust(5, '　')}\n{ilist14[snumlist[3]].ljust(5, '　')}\n```")
    await ctx.send(embed=embed)



#14人格ルーレット狩のみ
@bot.command()
async def pr14h(ctx):
    ilist14 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    hnumlist = []
    hcount = 0

    while hcount < 1:
        hran = random.randint(0, 7)
        hnumlist.append(hran)
        hcount += 1
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="ハンター", value=f"```\n{ilist14[hnumlist[0]]}\n```")
    await ctx.send(embed=embed)



#28人格ルーレット
@bot.command()
async def pr28(ctx):
    ilist28 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    snumlist = []
    hnumlist = []
    scount = 0
    hcount = 0

    while hcount < 2:
        hran = random.randint(0, 7)
        hnumlist.append(hran)
        hcount += 1

    while scount < 8:
        sran = random.randint(0, 7)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{ilist28[snumlist[0]].ljust(5, '　')} {ilist28[snumlist[1]].ljust(5, '　')}\n{ilist28[snumlist[2]].ljust(5, '　')} {ilist28[snumlist[3]].ljust(5, '　')}\n{ilist28[snumlist[4]].ljust(5, '　')} {ilist28[snumlist[5]].ljust(5, '　')}\n{ilist28[snumlist[6]].ljust(5, '　')} {ilist28[snumlist[7]].ljust(5, '　')}\n```")
    embed.add_field(name="ハンター", value=f"```\n{ilist28[hnumlist[0]]}\n{ilist28[hnumlist[1]]}\n```")
    await ctx.send(embed=embed)



#28人格ルーレット鯖のみ
@bot.command()
async def pr28s(ctx):
    ilist28 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    snumlist = []
    scount = 0

    while scount < 8:
        sran = random.randint(0, 7)
        snumlist.append(sran)
        scount += 1 
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="サバイバー", value=f"```\n{ilist28[snumlist[0]].ljust(5, '　')} {ilist28[snumlist[1]].ljust(5, '　')}\n{ilist28[snumlist[2]].ljust(5, '　')} {ilist28[snumlist[3]].ljust(5, '　')}\n{ilist28[snumlist[4]].ljust(5, '　')} {ilist28[snumlist[5]].ljust(5, '　')}\n{ilist28[snumlist[6]].ljust(5, '　')} {ilist28[snumlist[7]].ljust(5, '　')}\n```")
    await ctx.send(embed=embed)



#28人格ルーレット狩のみ
@bot.command()
async def pr28h(ctx):
    ilist28 = ['03', '06', '09', '36', '39', '69', '無凸', '人格なし']
    hnumlist = []
    hcount = 0

    while hcount < 2:
        hran = random.randint(0, 7)
        hnumlist.append(hran)
        hcount += 1
    
    embed = discord.Embed(
            title=f"人格ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
        
    embed.add_field(name="ハンター", value=f"```\n{ilist28[hnumlist[0]]}\n{ilist28[hnumlist[1]]}\n```")
    await ctx.send(embed=embed)



#14特質ルーレット
@bot.command()
async def tr14(ctx):
    tlist14 = ['リッスン', '異常', '興奮', '巡視者', '瞬間移動', '監視者', '神出鬼没', '移形']
    tnumlist = []
    tcount = 0

    while tcount < 1:
        tran = random.randint(0, 7)
        tnumlist.append(tran)
        tcount += 1

    embed = discord.Embed(
            title=f"特質ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
    
    embed.add_field(name="ハンター", value=f"```\n{tlist14[tnumlist[0]]}\n```")
    await ctx.send(embed=embed)



#28特質ルーレット
@bot.command()
async def tr28(ctx):
    tlist28 = ['リッスン', '異常', '興奮', '巡視者', '瞬間移動', '監視者', '神出鬼没', '移形']
    tnumlist = []
    tcount = 0

    while tcount < 2:
        tran = random.randint(0, 7)
        tnumlist.append(tran)
        tcount += 1

    embed = discord.Embed(
            title=f"特質ルーレット",
            color=0x00ff00, # フレーム色指定(今回は緑)
    )
    
    embed.add_field(name="ハンター", value=f"```\n{tlist28[tnumlist[0]]}\n{tlist28[tnumlist[1]]}\n```")
    await ctx.send(embed=embed)





# Botの実行
bot.run(TOKEN)