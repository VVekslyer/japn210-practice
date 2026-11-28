from pathlib import Path
import json, re, random
ROOT=Path(__file__).resolve().parents[1]
bank=[]
# Mark kanji with {written|reading}. All displayed Japanese is annotated here,
# rather than guessed by a client-side dictionary.
def add(kind,lesson,topic,prompt,answer,explain,options=None,**kw):
    ans=answer if isinstance(answer,list) else [answer]
    q=dict(id=f'{kind}-{sum(x["kind"]==kind for x in bank)+1:03}',kind=kind,lesson=lesson,topic=topic,prompt=prompt,answers=ans,explanation=explain,**kw)
    if options: q['options']=options
    bank.append(q)

def rows(s):
    return [x.split('~') for x in s.strip().splitlines() if x.strip()]
# Particle collocations and syntactic roles. Alternatives accepted when valid.
particle_groups=[
(23,'世話をする','The person or animal being cared for is marked with の.', 'の', '''
{友達|ともだち}が{留守|るす}の{間|あいだ}、ねこ@{世話|せわ}をしなければならない。
{両親|りょうしん}が{旅行|りょこう}している{間|あいだ}、{弟|おとうと}@{世話|せわ}をした。
{赤|あか}ちゃん@{世話|せわ}をするのは{大変|たいへん}だ。
{犬|いぬ}@{世話|せわ}をさせられて、{出|で}かけられなかった。
{子供|こども}@{世話|せわ}をしてくれる{人|ひと}がいない。'''),
(23,'お世話になる','Mark the person who takes care of you with に.','に','''
{留学|りゅうがく}している{間|あいだ}、ホストファミリー@お{世話|せわ}になりました。
{日本|にほん}にいたころ、{先生|せんせい}@ずいぶんお{世話|せわ}になった。
{両親|りょうしん}@お{世話|せわ}になってばかりはいられない。
この{会社|かいしゃ}では、{同僚|どうりょう}@お{世話|せわ}になっています。
{旅行|りょこう}の{間|あいだ}、{友達|ともだち}の{家族|かぞく}@お{世話|せわ}になった。'''),
(23,'同情・がっかり','同情する and がっかりする take に for the target/cause.','に','''
{泣|な}いている{彼|かれ}@{同情|どうじょう}して、{手伝|てつだ}ってあげた。
テストの{結果|けっか}@がっかりして、{何|なに}もしたくない。
どろぼうにお{金|かね}を{盗|ぬす}まれた{友達|ともだち}@{同情|どうじょう}した。
{試合|しあい}の{結果|けっか}@がっかりしたけど、{練習|れんしゅう}を{続|つづ}ける。
{両親|りょうしん}に{怒|おこ}られた{妹|いもうと}@{同情|どうじょう}した。'''),
(23,'我慢する','Mark what you endure or refrain from with を.','を','''
ゲームをしたかったけど、それ@{我慢|がまん}して{勉強|べんきょう}した。
おなかがすいていたのに、{昼|ひる}ご{飯|はん}@{我慢|がまん}させられた。
お{金|かね}をためるために、{旅行|りょこう}@{我慢|がまん}することにした。
{子供|こども}のころ、よくお{菓子|かし}@{我慢|がまん}させられた。
{試験|しけん}が{終|お}わるまで、{遊|あそ}びに{行|い}くの@{我慢|がまん}する。'''),
(23,'なくなる・やむ','The thing that disappears or stops is the subject: が.','が','''
{机|つくえ}の{上|うえ}に{置|お}いてあったスマホ@なくなってしまった。
{雨|あめ}@やんだら、{犬|いぬ}の{散歩|さんぽ}に{行|い}こう。
{留守|るす}の{間|あいだ}に、お{金|かね}@なくなった。
{飼|か}っていたねこ@いなくなって、{心配|しんぱい}している。
{会議|かいぎ}の{間|あいだ}に、かばん@なくなってしまった。'''),
(23,'気に入る','気に入る can take が or を for the thing liked.','が/を','''
この{町|まち}@{気|き}に{入|い}っているので、ずっと{住|す}みたい。
{友達|ともだち}にもらったプレゼント@{気|き}に{入|い}った。
{新|あたら}しい{仕事|しごと}@{気|き}に{入|い}っているようだ。
{日本|にほん}で{買|か}った{服|ふく}@{気|き}に{入|い}っている。
この{店|みせ}のケーキ@{気|き}に{入|い}ったので、また{来|き}たい。'''),
(23,'顔をする','A facial expression is marked with を in ～{顔|かお}をする.','を','''
どうしてそんな{悲|かな}しそうな{顔|かお}@しているの？
{彼|かれ}は{何|なに}も{知|し}らないような{顔|かお}@していた。
{試験|しけん}が{終|お}わって、みんな{楽|たの}しそうな{顔|かお}@している。
{怒|おこ}ったような{顔|かお}@しないでください。
{彼女|かのじょ}は{心配|しんぱい}そうな{顔|かお}@していた。'''),
(23,'違う・離れる','The comparison or point of separation can be marked with と; 離れる also accepts から.','と','''
{妹|いもうと}@{違|ちが}って、{私|わたし}は{辛|から}い{物|もの}が{好|す}きだ。
{日本|にほん}の{教育|きょういく}はカナダの{教育|きょういく}@{違|ちが}う。
この{答|こた}えは{先生|せんせい}の{答|こた}え@{違|ちが}っています。
{昔|むかし}@{違|ちが}って、{今|いま}はスマホで{連絡|れんらく}できる。
となりの{人|ひと}@{少|すこ}し{離|はな}れて{座|すわ}ってください。カンニングしやすくなりますから。'''),
(22,'間に合う','The event or deadline you make it in time for is marked に.','に','''
{急|いそ}がないと、{終電|しゅうでん}@{間|ま}に{合|あ}わないよ。
{会議|かいぎ}@{間|ま}に{合|あ}うように、{早|はや}く{出|で}かけた。
{走|はし}っても、クラス@{間|ま}に{合|あ}わなかった。
タクシーに{乗|の}れば、{試験|しけん}@{間|ま}に{合|あ}うかもしれない。
{準備|じゅんび}に{時間|じかん}がかかって、{約束|やくそく}の{時間|じかん}@{間|ま}に{合|あ}わなかった。'''),
(22,'翻訳する','The target language of a translation is marked に.','に','''
この{手紙|てがみ}を{英語|えいご}@ほんやくしていただけませんか。
{日本語|にほんご}の{本|ほん}を{中国語|ちゅうごくご}@ほんやくしたい。
{先生|せんせい}にこの{文|ぶん}を{日本語|にほんご}@ほんやくさせられた。
このメッセージを{英語|えいご}@ほんやくすれば、{彼|かれ}も{分|わ}かる。
{日本語|にほんご}を{韓国語|かんこくご}@ほんやくするのは{難|むずか}しい。'''),
(21,'気がつく','The thing you notice is marked に.','に','''
かばんがないこと@{気|き}がついたのは{駅|えき}に{着|つ}いてからだ。
{自分|じぶん}の{間違|まちが}い@やっと{気|き}がついた。
{寝|ね}ている{間|あいだ}に{雨|あめ}がやんだこと@{気|き}がつかなかった。
{彼|かれ}がいないこと@{気|き}がついて、{連絡|れんらく}した。
{机|つくえ}の{上|うえ}の{手紙|てがみ}@{気|き}がつきましたか。'''),
(21,'連絡する','The person you contact is marked に.','に','''
{終電|しゅうでん}に{間|ま}に{合|あ}わないので、{両親|りょうしん}@{連絡|れんらく}した。
{会議|かいぎ}が{終|お}わるまで、{私|わたし}@{連絡|れんらく}しないでください。
{同僚|どうりょう}@{連絡|れんらく}しても、{返事|へんじ}が{来|こ}なかった。
どろぼうに{入|はい}られたら、すぐ{警察|けいさつ}@{連絡|れんらく}しなさい。
{日本|にほん}に{着|つ}いたら、ホストファミリー@{連絡|れんらく}することにしている。'''),
(21,'受け身','The agent in these passive sentences is marked に (から also possible for praise).','に','''
{電車|でんしゃ}の{中|なか}で、{知|し}らない{人|ひと}@{足|あし}を{踏|ふ}まれた。
{子供|こども}のころ、{兄|あに}@よくいじめられた。
{寝|ね}ている{間|あいだ}に、どろぼう@かばんを{盗|ぬす}まれた。
{公園|こうえん}で{蚊|か}@{刺|さ}されてしまった。
{弟|おとうと}@カメラを{壊|こわ}されて、{怒|おこ}った。'''),
(21,'てある','In these result-state constructions, the object left prepared is marked が.','が','''
{壁|かべ}にポスター@{貼|は}ってあります。
{机|つくえ}の{上|うえ}に{手紙|てがみ}@{置|お}いてあるよ。
プレゼントの{準備|じゅんび}はできた？ うん、プレゼント@もう{包|つつ}んである。
{会議|かいぎ}のために、いす@{並|なら}べてあります。
ドアに{名前|なまえ}@{書|か}いてある。'''),
(21,'てほしい','The person you want to act is normally marked に.','に','''
{両親|りょうしん}@{私|わたし}のことをあきらめないでほしい。
{友達|ともだち}@{日本語|にほんご}の{勉強|べんきょう}を{手伝|てつだ}ってほしい。
{弟|おとうと}@もう{少|すこ}し{静|しず}かにしてほしいなあ。
{先生|せんせい}@{昔|むかし}の{話|はなし}をしてほしい。
{彼|かれ}@もっと{連絡|れんらく}してほしい。'''),
(22,'使役','With a transitive verb, the causee is marked に.','に','''
{社長|しゃちょう}はよく{同僚|どうりょう}@コピーを{取|と}らせる。
{母|はは}は{弟|おとうと}@{部屋|へや}の{掃除|そうじ}をさせた。
{親|おや}は{子供|こども}@{野菜|やさい}を{食|た}べさせる。
{先生|せんせい}は{学生|がくせい}@スピーチをさせた。
{姉|あね}は{妹|いもうと}@{重|おも}い{荷物|にもつ}を{持|も}たせた。'''),
(23,'使役受け身','The person who forces the action is marked に.','に','''
{子供|こども}のころ、{親|おや}@ピアノを{習|なら}わされた。
{私|わたし}は{先生|せんせい}@{同|おな}じ{文|ぶん}を{何度|なんど}も{書|か}かされた。
バイトで{店長|てんちょう}@{長|なが}い{時間|じかん}{働|はたら}かされた。
{友達|ともだち}@{好|す}きじゃない{映画|えいが}を{見|み}させられた。
{父|ちち}@{車|くるま}を{洗|あら}わされた。'''),
(23,'答える・心配','答える takes に for the question; 心配だ takes が for the concern.','に','''
{先生|せんせい}の{質問|しつもん}@{答|こた}えられなくて、{困|こま}った。
{難|むずか}しい{質問|しつもん}@{答|こた}えさせられた。
この{質問|しつもん}@{日本語|にほんご}で{答|こた}えなさい。
{全部|ぜんぶ}の{質問|しつもん}@{答|こた}えるまで、{帰|かえ}ってはいけません。
{彼|かれ}は{私|わたし}の{質問|しつもん}@{答|こた}えてくれなかった。'''),
(21,'準備・場所','For a placement destination, use に (or へ where natural).','に','''
{机|つくえ}の{上|うえ}@{本|ほん}を{置|お}いておいてください。
{壁|かべ}@ポスターを{貼|は}りました。
かばんの{中|なか}@スマホを{入|い}れたのに、なくなった。
{冷蔵庫|れいぞうこ}@{牛乳|ぎゅうにゅう}を{入|い}れてある。
ドア@{名前|なまえ}を{書|か}いておきました。'''),
(22,'心配・びっくり','心配だ takes が; びっくりする takes に.','が','''
{週末|しゅうまつ}は{台風|たいふう}@{心配|しんぱい}ですね。
{帰|かえ}ってこない{子供|こども}@{心配|しんぱい}だ。
{明日|あした}の{試験|しけん}の{結果|けっか}@{心配|しんぱい}で{眠|ねむ}れない。
{留学|りゅうがく}している{妹|いもうと}@{心配|しんぱい}です。
お{金|かね}がなくなって、これからの{生活|せいかつ}@{心配|しんぱい}だ。''')]
for lesson,topic,exp,ans,lines in particle_groups:
    for line in lines.strip().splitlines():
        add('particle',lesson,topic,line.replace('@','___'),ans.split('/'),exp)
# Contrast questions: correct option first in source, shuffled per attempt.
contrast_data=[
(23,'まで / までに','まで = duration endpoint; までに = deadline for completion.', '''
{卒業|そつぎょう}する___、この{町|まち}に{住|す}み{続|つづ}けるつもりです。~まで~までに
{会議|かいぎ}が{始|はじ}まる___、{本|ほん}の{準備|じゅんび}を{終|お}わらせてください。~までに~まで
{雨|あめ}がやむ___、ここで{待|ま}っていよう。~まで~までに
{来週|らいしゅう}の{月曜日|げつようび}___、レポートを{出|だ}さなければいけません。~までに~まで
{終電|しゅうでん}が{出|で}る___、{駅|えき}に{着|つ}かなければ。~までに~まで
{先生|せんせい}が{来|く}る___、ずっとここで{待|ま}たされた。~まで~までに
{両親|りょうしん}が{帰|かえ}ってくる___、{部屋|へや}の{掃除|そうじ}をすませなさい。~までに~まで
{試験|しけん}が{終|お}わる___、ゲームをしないことにした。~まで~までに
{八時|はちじ}___、{必|かなら}ず{家|いえ}に{帰|かえ}ってきなさい。~までに~まで
{友達|ともだち}が{戻|もど}ってくる___、{犬|いぬ}の{世話|せわ}をしてあげる。~まで~までに
{留学|りゅうがく}する___、お{金|かね}を{十万円|じゅうまんえん}ためたい。~までに~まで
{全部|ぜんぶ}{分|わ}かる___、{何度|なんど}も{読|よ}むつもりだ。~まで~までに'''),
(21,'間 / 間に','間 emphasizes a continuing activity; 間に places an event within that interval.', '''
{寝|ね}ている___、どろぼうに{入|はい}られた。~{間|あいだ}に~{間|あいだ}
{両親|りょうしん}が{留守|るす}の___、ずっと{犬|いぬ}の{世話|せわ}をしていた。~{間|あいだ}~{間|あいだ}に
{昼寝|ひるね}をしている___、{電話|でんわ}が{一回|いっかい}あった。~{間|あいだ}に~{間|あいだ}
{会議|かいぎ}の___、ずっと{立|た}っていた。~{間|あいだ}~{間|あいだ}に
{友達|ともだち}が{買|か}い{物|もの}をしている___、{一度|いちど}{家|いえ}に{帰|かえ}った。~{間|あいだ}に~{間|あいだ}
{母|はは}が{入院|にゅういん}している___、{毎日|まいにち}{晩|ばん}ご{飯|はん}を{作|つく}った。~{間|あいだ}~{間|あいだ}に
{私|わたし}が{留守|るす}の___、{机|つくえ}の{上|うえ}のスマホがなくなった。~{間|あいだ}に~{間|あいだ}
{映画|えいが}を{見|み}ている___、ずっと{泣|な}いていた。~{間|あいだ}~{間|あいだ}に
{大学|だいがく}にいる___、{一度|いちど}は{日本|にほん}に{留学|りゅうがく}したい。~{間|あいだ}に~{間|あいだ}
{電車|でんしゃ}に{乗|の}っている___、ずっと{本|ほん}を{読|よ}んでいた。~{間|あいだ}~{間|あいだ}に'''),
(23,'ことにする / ことにしている','A new decision uses ことにする; an established personal routine uses ことにしている.', '''
たった{今|いま}{決|き}めた。{来年|らいねん}{留学|りゅうがく}する___。~ことにした~ことにしている
{健康|けんこう}のために、{毎朝|まいあさ}{散歩|さんぽ}する___。もう{三年|さんねん}も{続|つづ}けている。~ことにしている~ことにした
{今日|きょう}{決|き}めたんだけど、{来月|らいげつ}からバイトをやめる___。~ことにした~ことにしていた
{私|わたし}はいつも{寝|ね}る{前|まえ}にメッセージをチェックする___。~ことにしている~ことにする
{友達|ともだち}と{相談|そうだん}して、{明日|あした}は{電車|でんしゃ}で{行|い}く___。さっき{決|き}めた。~ことにした~ことにしている
{昔|むかし}から、{日曜日|にちようび}には{両親|りょうしん}に{連絡|れんらく}する___。~ことにしている~ことにした
{今度|こんど}の{旅行|りょこう}は、ホテルに{泊|と}まらない___。たった{今|いま}{決|き}めた。~ことにした~ことにしていた
{環境|かんきょう}のために、{毎日|まいにち}{水|みず}を{大切|たいせつ}にする___。これが{私|わたし}のいつもの{習慣|しゅうかん}だ。~ことにしている~ことにした
まだ{決|き}めていなかったが、たった{今|いま}、{日本語|にほんご}の{勉強|べんきょう}を{続|つづ}ける___。~ことにした~ことにしていた
もう{何年|なんねん}も、{夜|よる}はコーヒーを{飲|の}まない___。~ことにしている~ことにした'''),
(23,'使役 / 使役受け身','Identify who forces the action and who is forced. Causative makes/lets; causative-passive is made to do.', '''
{子供|こども}のころ、{私|わたし}は{母|はは}に{嫌|きら}いな{野菜|やさい}を___。~{食|た}べさせられた~{食|た}べさせた
{母|はは}は{弟|おとうと}に{野菜|やさい}を___。~{食|た}べさせた~{食|た}べさせられた
{先生|せんせい}は{学生|がくせい}に{漢字|かんじ}を{何度|なんど}も___。~{書|か}かせた~{書|か}かされた
{学生|がくせい}は{先生|せんせい}に{同|おな}じ{漢字|かんじ}を{何度|なんど}も___。~{書|か}かされた~{書|か}かせた
{社長|しゃちょう}は{私|わたし}に{長|なが}いスピーチを___。~させた~させられた
{私|わたし}は{社長|しゃちょう}に{長|なが}いスピーチを___。~させられた~させた
{兄|あに}は{弟|おとうと}に{荷物|にもつ}を___。~{持|も}たせた~{持|も}たされた
{弟|おとうと}は{兄|あに}に{重|おも}い{荷物|にもつ}を___ので、{疲|つか}れてしまった。~{持|も}たされた~{持|も}たせた
{親|おや}は{子供|こども}を{外|そと}で___。~{遊|あそ}ばせた~{遊|あそ}ばされた
{私|わたし}は{親|おや}に{雨|あめ}の{中|なか}を___。いやだった。~{歩|ある}かされた~{歩|ある}かせた
{父|ちち}は{妹|いもうと}に{車|くるま}を___。~{洗|あら}わせた~{洗|あら}わされた
{妹|いもうと}は{父|ちち}に{車|くるま}を___。~{洗|あら}わされた~{洗|あら}わせた
{店長|てんちょう}は{学生|がくせい}を{夜|よる}{遅|おそ}くまで___。~{働|はたら}かせた~{働|はたら}かされた
{私|わたし}は{店長|てんちょう}に{夜|よる}{遅|おそ}くまで___。~{働|はたら}かされた~{働|はたら}かせた
{母|はは}は{子供|こども}に{部屋|へや}を___。~{掃除|そうじ}させた~{掃除|そうじ}させられた
{子供|こども}は{母|はは}に{部屋|へや}を___。~{掃除|そうじ}させられた~{掃除|そうじ}させた'''),
(21,'受け身 / てもらう','Passive describes an action received; てもらう emphasizes a benefit received. Follow the given context.', '''
{頼|たの}んでもいないのに、{弟|おとうと}に{大切|たいせつ}な{手紙|てがみ}を___。~{読|よ}まれた~{読|よ}んでもらった
{読|よ}めない{漢字|かんじ}があったので、{先生|せんせい}に{手紙|てがみ}を___。~{読|よ}んでもらった~{読|よ}まれた
{留守|るす}の{間|あいだ}に、どろぼうにお{金|かね}を___。~{取|と}られた~{取|と}ってもらった
{荷物|にもつ}が{重|おも}かったので、{友達|ともだち}に{持|も}っていたかばんを___。{助|たす}かった。~{持|も}ってもらった~{持|も}たれた
{誰|だれ}かにスマホを___ので、{警察|けいさつ}に{連絡|れんらく}した。~{盗|ぬす}まれた~{盗|ぬす}んでもらった
{頼|たの}んで、{友達|ともだち}に{日本語|にほんご}の{作文|さくぶん}を___。~{直|なお}してもらった~{直|なお}された
{電車|でんしゃ}で{知|し}らない{人|ひと}に{足|あし}を___。{痛|いた}かった。~{踏|ふ}まれた~{踏|ふ}んでもらった
{道|みち}が{分|わ}からなかったので、{駅|えき}の{人|ひと}に{道|みち}を___。~{教|おし}えてもらった~{教|おし}えさせられた
{私|わたし}が{寝|ね}ている{間|あいだ}に、{弟|おとうと}にケーキを___。{楽|たの}しみにしていたのに。~{食|た}べられた~{食|た}べてもらった
{自分|じぶん}では{重|おも}すぎてできなかったので、{同僚|どうりょう}に{荷物|にもつ}を___。~{運|はこ}んでもらった~{運|はこ}ばされた'''),
(21,'する / なる','Adjective + する changes something deliberately (object を); なる describes a change of state (subject が).', '''
{環境|かんきょう}のために、{町|まち}をもっときれいに___。~する~なる
{掃除|そうじ}したので、{部屋|へや}がきれいに___。~なった~した
テレビの{音|おと}をもう{少|すこ}し{小|ちい}さく___ください。~して~なって
{雨|あめ}がやんで、{天気|てんき}がよく___。~なった~した
{子供|こども}の{部屋|へや}を{明|あか}るく___ために、{窓|まど}を{開|あ}けた。~する~なる
{日本語|にほんご}を{毎日|まいにち}{話|はな}せば、もっと{上手|じょうず}に___よ。~なる~する
{社長|しゃちょう}は{会議|かいぎ}の{時間|じかん}を{短|みじか}く___。~した~なった
{冬|ふゆ}になって、{日|ひ}が{短|みじか}く___。~なった~した
{荷物|にもつ}を{少|すこ}し{軽|かる}く___ほしい。~して~なって
{薬|くすり}を{飲|の}んだので、{母|はは}は{元気|げんき}に___。~なった~した'''),
(22,'のに / ても / ば','のに expresses an actual surprising contrast; ても means even if; ば states a condition.', '''
{毎日|まいにち}{練習|れんしゅう}していた___、{試合|しあい}に{負|ま}けてしまった。~のに~ば
{明日|あした}{雨|あめ}が___、{試合|しあい}は{予定|よてい}どおり{行|おこな}います。~{降|ふ}っても~{降|ふ}ったのに
{薬|くすり}を___、たぶん{元気|げんき}になりますよ。~{飲|の}めば~{飲|の}んだのに
{約束|やくそく}した___、{彼|かれ}は{来|こ}なかった。~のに~ば
どんなに{忙|いそが}しく___、{毎日|まいにち}{勉強|べんきょう}することにしている。~ても~のに
{急|いそ}げ___、{終電|しゅうでん}に{間|ま}に{合|あ}うかもしれない。~ば~ても
{天気|てんき}がいい___、{外|そと}で{遊|あそ}ばせてくれなかった。~のに~ば
{高|たか}く___、{気|き}に{入|い}れば{買|か}うつもりです。~ても~のに
{時間|じかん}があれ___、{手伝|てつだ}ってあげられるよ。~ば~のに
{休|やす}みだった___、{会社|かいしゃ}で{働|はたら}かされた。~のに~ば'''),
(22,'ように / ような','ように modifies a verb/adjective; ような modifies a noun.', '''
{鳥|とり}の___{空|そら}を{飛|と}びたい。~ように~ような
{夢|ゆめ}の___{生活|せいかつ}をしたい。~ような~ように
{先生|せんせい}の___{日本語|にほんご}を{上手|じょうず}に{話|はな}したい。~ように~ような
{山|やま}の___ケーキを{作|つく}った。~ような~ように
{魚|さかな}の___{泳|およ}げるようになりたい。~ように~ような
{子供|こども}の___{顔|かお}をして{泣|な}いていた。~ような~ように'''),
(21,'てある / ている','Intentional preparation is expressed by transitive てある; spontaneous resulting state by intransitive ている.', '''
{会議|かいぎ}の{準備|じゅんび}をしたので、{窓|まど}が___。~{開|あ}けてある~{開|あ}いてある
{風|かぜ}で{窓|まど}が___。~{開|あ}いている~{開|あ}いてある
{留守|るす}にするため、ドアが___。~{閉|し}めてある~{閉|し}まってある
{電気|でんき}が{自然|しぜん}に___。~{消|き}えている~{消|き}えてある
お{客|きゃく}さんが{来|く}るので、いすが___。~{並|なら}べてある~{並|なら}んである
{机|つくえ}の{上|うえ}に{本|ほん}が___。{私|わたし}が{準備|じゅんび}しておいたんだ。~{置|お}いてある~{置|お}かれている'''),
(22,'させてくれる / させてもらう','くれる: the giver is subject; もらう: the receiver is subject, with the giver marked に.', '''
{先生|せんせい}は{私|わたし}に{早|はや}く{帰|かえ}らせて___。~くれた~もらった
{私|わたし}は{先生|せんせい}に{早|はや}く{帰|かえ}らせて___。~もらった~くれた
{両親|りょうしん}は{私|わたし}に{留学|りゅうがく}させて___。~くれた~もらった
{私|わたし}は{両親|りょうしん}に{留学|りゅうがく}させて___。~もらった~くれた
{社長|しゃちょう}は{私|わたし}に{休|やす}ませて___。~くれた~もらった
{私|わたし}は{社長|しゃちょう}に{休|やす}ませて___。~もらった~くれた'''),
(23,'方 / の','A method uses the verb stem + 方; a nominalized action uses dictionary form + の.', '''
このアプリの{使|つか}い___を{教|おし}えてください。~{方|かた}~の
{漢字|かんじ}を{覚|おぼ}える___が{苦手|にがて}です。~の~{方|かた}
この{料理|りょうり}の{作|つく}り___が{分|わ}かりません。~{方|かた}~の
{日本語|にほんご}で{話|はな}す___が{好|す}きです。~の~{方|かた}''')]
for lesson,topic,exp,lines in contrast_data:
    for p,a,b,*others in rows(lines): add('contrast',lesson,topic,p,a,exp,[a,b,*others])
# Conjugation families. Each entry has two different contexts (choice and typed).
# Surface forms include readings for the kanji stem. Godan short causative-passive
# variants are accepted on written responses except verbs ending in す.
VERBS={}
for line in '''
{読|よ}む~u~よむ
{書|か}く~u~かく
{運|はこ}ぶ~u~はこぶ
{持|も}つ~u~もつ
{洗|あら}う~u~あらう
{食|た}べる~r~たべる
{飲|の}む~u~のむ
{見|み}る~r~みる
{覚|おぼ}える~r~おぼえる
{練習|れんしゅう}する~s~れんしゅうする
{掃除|そうじ}する~s~そうじする
ほんやくする~s~ほんやくする
{取|と}る~u~とる
{話|はな}す~u~はなす
{待|ま}つ~u~まつ
{習|なら}う~u~ならう
{作|つく}る~u~つくる
{買|か}う~u~かう
{片付|かたづ}ける~r~かたづける
{調|しら}べる~r~しらべる
{盗|ぬす}む~u~ぬすむ
{踏|ふ}む~u~ふむ
{褒|ほ}める~r~ほめる
{壊|こわ}す~u~こわす
{起|お}きる~r~おきる
{帰|かえ}る~u~かえる
{行|い}く~u~いく
{来|く}る~k~くる
{置|お}く~u~おく
{貼|は}る~u~はる
{包|つつ}む~u~つつむ
{開|あ}ける~r~あける
{閉|し}める~r~しめる
{並|なら}べる~r~ならべる
{入|い}れる~r~いれる
{続|つづ}ける~r~つづける
{連絡|れんらく}する~s~れんらくする
{急|いそ}ぐ~u~いそぐ
{走|はし}る~u~はしる
{働|はたら}く~u~はたらく
{寝|ね}る~r~ねる
{遊|あそ}ぶ~u~あそぶ
{答|こた}える~r~こたえる
{着替|きが}える~r~きがえる
{貯|た}める~r~ためる
{泣|な}く~u~なく
{怒|おこ}る~u~おこる
{間|ま}に{合|あ}う~u~まにあう
{泳|およ}ぐ~u~およぐ
{手伝|てつだ}う~u~てつだう
{言|い}う~u~いう
{忘|わす}れる~r~わすれる
{出|だ}す~u~だす
{払|はら}う~u~はらう
{通|かよ}う~u~かよう
{勉強|べんきょう}する~s~べんきょうする
{卒業|そつぎょう}する~s~そつぎょうする
{刺|さ}す~u~さす
いじめる~r~いじめる
{見|み}つける~r~みつける
{送|おく}る~u~おくる
{触|さわ}る~u~さわる
{休|やす}む~u~やすむ
{貸|か}す~u~かす
{教|おし}える~r~おしえる
{終|お}わる~u~おわる
{決|き}める~r~きめる
{住|す}む~u~すむ
{乗|の}る~u~のる
'''.strip().splitlines():
    v,t,k=line.split('~'); VERBS[k]=(v,t)

def forms(key):
    v,t=VERBS[key]; last=v[-1]; stem=v[:-1]
    if t=='u':
        a=dict(zip('うくぐすつぬぶむる','わかがさたなばまら'))[last]
        i=dict(zip('うくぐすつぬぶむる','いきぎしちにびみり'))[last]
        e=dict(zip('うくぐすつぬぶむる','えけげせてねべめれ'))[last]
        te={'う':'って','つ':'って','る':'って','む':'んで','ぶ':'んで','ぬ':'んで','く':'いて','ぐ':'いで','す':'して'}[last]
        if key=='いく':te='って'
        past=te[:-1]+('だ' if te[-1]=='で' else 'た')
        f={'passive':stem+a+'れる','causative':stem+a+'せる','cp':stem+a+'せられる','shortcp':stem+a+'される' if last!='す' else stem+a+'せられる','te':stem+te,'past':stem+past,'negative':stem+a+'ない','stem':stem+i,'ba':stem+e+'ば','potential':stem+e+'る'}
    elif t=='r':
        f={'passive':stem+'られる','causative':stem+'させる','cp':stem+'させられる','te':stem+'て','past':stem+'た','negative':stem+'ない','stem':stem,'ba':stem+'れば','potential':stem+'られる'}
    elif t=='s':
        base=v[:-2]; f={k:base+s for k,s in {'passive':'される','causative':'させる','cp':'させられる','te':'して','past':'した','negative':'しない','stem':'し','ba':'すれば','potential':'できる'}.items()}
    else:
        f={'passive':'{来|こ}られる','causative':'{来|こ}させる','cp':'{来|こ}させられる','te':'{来|き}て','past':'{来|き}た','negative':'{来|こ}ない','stem':'{来|き}','ba':'{来|く}れば','potential':'{来|こ}られる'}
    f.setdefault('shortcp',f['cp']); f['dictionary']=v
    for x in ('passive','causative','cp','shortcp','potential'):
        f[x+'past']=f[x][:-1]+'た'; f[x+'polite']=f[x][:-1]+'ました'; f[x+'te']=f[x][:-1]+'て'
    f['nasa']=f['stem']+'なさい'; f['temo']=f['te']+'も'; f['negte']=f['negative'][:-1]+'くて'; f['naide']=f['negative']+'で'
    return f

# Ten families, ten pairs each. Some forms are explicitly requested; contextual
# contrasts without an explicit form are in the separate contrast bank.
conj_groups=[
(21,'受け身 (passive)','passivepast',['causativepast','cppast'],'Use the passive past: the subject experiences someone else’s action.', '''
ぬすむ~{留守|るす}の{間|あいだ}に、{私|わたし}はどろぼうにお{金|かね}を___。~{旅行|りょこう}している{間|あいだ}に、{友達|ともだち}はパスポートを___。
ふむ~{電車|でんしゃ}で{私|わたし}は{知|し}らない{人|ひと}に{足|あし}を___。~バスの{中|なか}で{弟|おとうと}は{足|あし}を___。
こわす~{私|わたし}は{弟|おとうと}にカメラを___。~{大切|たいせつ}な{時計|とけい}を{子供|こども}に___。
ほめる~{私|わたし}は{先生|せんせい}に{作文|さくぶん}を___。~{彼|かれ}は{社長|しゃちょう}に___ので、うれしかった。
よむ~{私|わたし}は{妹|いもうと}に{手紙|てがみ}を___。~{留守|るす}の{間|あいだ}に、{母|はは}にメールを___。
とる~{私|わたし}はどろぼうにかばんを___。~{電車|でんしゃ}でさいふを___。
さす~{公園|こうえん}で{蚊|か}に___。~{寝|ね}ている{間|あいだ}に{蚊|か}に___。
いじめる~{子供|こども}のころ、{私|わたし}は{兄|あに}に___。~{学校|がっこう}で{友達|ともだち}に___。
たべる~{私|わたし}は{弟|おとうと}にケーキを___。~{昼寝|ひるね}をしている{間|あいだ}に、{犬|いぬ}にお{菓子|かし}を___。
みつける~{私|わたし}は{警察|けいさつ}に___。~{隠|かく}れていた{犯人|はんにん}はすぐ{警察|けいさつ}に___。'''),
(22,'使役 (causative)','causativepast',['passivepast','cppast'],'Use causative past: the subject makes or lets someone do something.', '''
かく~{先生|せんせい}は{学生|がくせい}に{漢字|かんじ}を___。~{母|はは}は{弟|おとうと}に{手紙|てがみ}を___。
はこぶ~{社長|しゃちょう}は{私|わたし}に{荷物|にもつ}を___。~{父|ちち}は{兄|あに}に{重|おも}い{荷物|にもつ}を___。
のむ~{母|はは}は{子供|こども}に{薬|くすり}を___。~{父|ちち}は{弟|おとうと}に{牛乳|ぎゅうにゅう}を___。
おぼえる~{先生|せんせい}は{私|わたし}たちに{単語|たんご}を___。~{父|ちち}は{妹|いもうと}に{電話番号|でんわばんごう}を___。
れんしゅうする~{先生|せんせい}は{学生|がくせい}に{毎日|まいにち}___。~{母|はは}は{弟|おとうと}にピアノを___。
そうじする~{親|おや}は{子供|こども}に{部屋|へや}を___。~{店長|てんちょう}は{私|わたし}にトイレを___。
はなす~{先生|せんせい}は{学生|がくせい}に{日本語|にほんご}を___。~{社長|しゃちょう}は{同僚|どうりょう}に{英語|えいご}で___。
つくる~{母|はは}は{妹|いもうと}に{晩|ばん}ご{飯|はん}を___。~{父|ちち}は{弟|おとうと}にケーキを___。
かう~{母|はは}は{弟|おとうと}に{牛乳|ぎゅうにゅう}を___。~{先生|せんせい}は{学生|がくせい}に{辞書|じしょ}を___。
しらべる~{先生|せんせい}は{学生|がくせい}に{言葉|ことば}の{意味|いみ}を___。~{社長|しゃちょう}は{私|わたし}に{会議|かいぎ}の{時間|じかん}を___。'''),
(23,'使役受け身 (causative-passive)','cppast',['causativepast','passivepast'],'Use causative-passive past: someone was made to perform an action.', '''
もつ~{私|わたし}は{兄|あに}に{重|おも}い{荷物|にもつ}を___。~{弟|おとうと}は{父|ちち}にかばんを___。
あらう~{私|わたし}は{母|はは}に{皿|さら}を___。~{妹|いもうと}は{父|ちち}に{車|くるま}を___。
たべる~{子供|こども}のころ、{親|おや}に{嫌|きら}いな{野菜|やさい}を___。~おなかがいっぱいなのに、{母|はは}にご{飯|はん}を___。
はたらく~バイトで{店長|てんちょう}に{夜|よる}{遅|おそ}くまで___。~{日曜日|にちようび}なのに、{社長|しゃちょう}に___。
ならう~{子供|こども}のころ、{親|おや}にピアノを___。~{妹|いもうと}は{親|おや}に{英語|えいご}を___。
ほんやくする~{先生|せんせい}に{長|なが}い{文|ぶん}を___。~バイトで{日本語|にほんご}の{手紙|てがみ}を___。
まつ~{私|わたし}は{友達|ともだち}に{駅|えき}で{一時間|いちじかん}も___。~{病院|びょういん}で{三時間|さんじかん}も___。
かたづける~{母|はは}に{部屋|へや}を___。~{遊|あそ}びに{行|い}きたかったのに、{父|ちち}に{机|つくえ}の{上|うえ}を___。
くる~{休|やす}みだったのに、{社長|しゃちょう}に{会社|かいしゃ}に___。~{病気|びょうき}だったのに、{先生|せんせい}に{学校|がっこう}に___。
はなす~{先生|せんせい}にみんなの{前|まえ}で___。~{母|はは}に{電話|でんわ}で{日本語|にほんご}を___。'''),
(21,'〜てある','te',['past','stem'],'Use the te-form before ある to express a prepared state.', '''
おく~{机|つくえ}の{上|うえ}に{本|ほん}が___あります。~{部屋|へや}の{中|なか}に{荷物|にもつ}が___ある。
はる~{壁|かべ}にポスターが___あります。~ドアに{紙|かみ}が___ある。
つつむ~プレゼントがもう___あります。~お{返|かえ}しのプレゼントが___ある。
あける~{部屋|へや}の{窓|まど}が___あります。~お{客|きゃく}さんのためにドアが___ある。
しめる~{留守|るす}なので{窓|まど}が___あります。~{寒|さむ}いのでドアが___ある。
ならべる~{会議|かいぎ}のためにいすが___あります。~{机|つくえ}の{上|うえ}にお{皿|さら}が___ある。
いれる~{冷蔵庫|れいぞうこ}に{飲|の}み{物|もの}が___あります。~かばんに{教科書|きょうかしょ}が___ある。
かく~{黒板|こくばん}に{宿題|しゅくだい}が___あります。~{紙|かみ}に{名前|なまえ}が___ある。
かう~パーティーのためにプレゼントが___あります。~{晩|ばん}ご{飯|はん}のために{野菜|やさい}が___ある。
つくる~みんなの{昼|ひる}ご{飯|はん}が___あります。~{誕生日|たんじょうび}のためにケーキが___ある。'''),
(21,'〜てほしい','te',['causativete','passivete'],'Use the ordinary te-form before ほしい to say you want someone to do something.', '''
れんらくする~{彼|かれ}にもっと___ほしい。~{妹|いもうと}に{毎日|まいにち}___ほしいです。
てつだう~{弟|おとうと}に{掃除|そうじ}を___ほしい。~{友達|ともだち}に{宿題|しゅくだい}を___ほしいです。
はなす~{先生|せんせい}に{昔|むかし}のことを___ほしい。~{父|ちち}に{若|わか}いころのことを___ほしいです。
おきる~{子供|こども}にもう{少|すこ}し{早|はや}く___ほしい。~{兄|あに}に{七時|しちじ}までに___ほしいです。
かえる~{夫|おっと}に{早|はや}く___ほしい。~{弟|おとうと}に{夜|よる}{八時|はちじ}までに___ほしいです。
つづける~{彼女|かのじょ}に{勉強|べんきょう}を___ほしい。~{妹|いもうと}にピアノの{練習|れんしゅう}を___ほしいです。
まつ~{友達|ともだち}にもう{少|すこ}し___ほしい。~{先生|せんせい}に{私|わたし}が{答|こた}えるまで___ほしいです。
そうじする~{子供|こども}に{自分|じぶん}の{部屋|へや}を___ほしい。~{同僚|どうりょう}に{机|つくえ}の{上|うえ}を___ほしいです。
おくる~{父|ちち}に{写真|しゃしん}を___ほしい。~{友達|ともだち}にメールを___ほしいです。
きがえる~{子供|こども}にすぐ___ほしい。~{弟|おとうと}に{出|で}かける{前|まえ}に___ほしいです。'''),
(22,'〜ば','ba',['temo','past'],'Use the conditional ば form.', '''
いそぐ~___、{終電|しゅうでん}に{間|ま}に{合|あ}います。~___、クラスに{間|ま}に{合|あ}うかもしれない。
のむ~{薬|くすり}を___、{元気|げんき}になりますよ。~{水|みず}を___、{少|すこ}し{元気|げんき}になるかもしれない。
れんしゅうする~{毎日|まいにち}___、{上手|じょうず}になります。~もっと___、{試合|しあい}に{勝|か}てるかもしれない。
いく~{日本|にほん}に___、{日本語|にほんご}を{話|はな}すことができる。~{警察|けいさつ}に___、{助|たす}けてもらえるかもしれない。
よむ~この{本|ほん}を___、{答|こた}えが{分|わ}かります。~{手紙|てがみ}を___、{彼|かれ}の{気持|きも}ちが{分|わ}かる。
きく~{先生|せんせい}に___、{分|わ}かるかもしれません。~ホストファミリーに___、{道|みち}が{分|わ}かるよ。
たべる~{野菜|やさい}を___、{体|からだ}にいいですよ。~もう{少|すこ}し___、おなかがいっぱいになるよ。
まつ~もう{少|すこ}し___、{雨|あめ}がやむかもしれない。~ここで___、{友達|ともだち}が{来|く}るかもしれない。
ねる~{早|はや}く___、{明日|あした}{元気|げんき}になります。~もう{少|すこ}し___、{疲|つか}れが{取|と}れるかもしれない。
しらべる~{辞書|じしょ}で___、{意味|いみ}が{分|わ}かります。~インターネットで___、{電車|でんしゃ}の{時間|じかん}が{分|わ}かる。'''),
(22,'〜なさい','nasa',['dictionary','past'],'A command uses the masu-stem followed by なさい.', '''
かく~{名前|なまえ}をここに___。~{答|こた}えを{日本語|にほんご}で___。
おきる~{明日|あした}は{早|はや}く___。~{朝|あさ}{七時|しちじ}までに___。
たべる~{野菜|やさい}も___。~{冷|つめ}たくなる{前|まえ}に___。
そうじする~{部屋|へや}を___。~{客|きゃく}が{来|く}るまでにトイレを___。
よむ~この{本|ほん}を___。~{先生|せんせい}の{手紙|てがみ}を___。
かえる~{夜|よる}{八時|はちじ}までに___。~{雨|あめ}が{降|ふ}る{前|まえ}に___。
まつ~ここで___。~{私|わたし}が{戻|もど}ってくるまで___。
くる~{明日|あした}も{学校|がっこう}に___。~{会議|かいぎ}の{前|まえ}に{会社|かいしゃ}に___。
はなす~もっと{大|おお}きな{声|こえ}で___。~クラスでは{日本語|にほんご}で___。
かたづける~{机|つくえ}の{上|うえ}を___。~{遊|あそ}びに{行|い}く{前|まえ}に{部屋|へや}を___。'''),
(23,'〜ても','temo',['ba','past'],'Use the te-form + も to express even if.', '''
いそぐ~___、{終電|しゅうでん}に{間|ま}に{合|あ}わないだろう。~___、もう{会議|かいぎ}には{間|ま}に{合|あ}わない。
れんしゅうする~どんなに___、うまくできない。~{毎日|まいにち}___、すぐには{上手|じょうず}にならない。
きく~{先生|せんせい}に___、たぶん{答|こた}えてくれない。~{何度|なんど}___、{分|わ}からないかもしれない。
ねる~どんなに___、{疲|つか}れが{取|と}れない。~たくさん___、まだ{眠|ねむ}い。
たべる~たくさん___、すぐおなかがすく。~これを___、おなかがいっぱいにならない。
いく~{駅|えき}に___、もう{電車|でんしゃ}はないよ。~{今|いま}{学校|がっこう}に___、{先生|せんせい}はいないと思う。
しらべる~{辞書|じしょ}で___、{意味|いみ}が{分|わ}からなかった。~いくら___、{答|こた}えが{見|み}つからない。
まつ~{一時間|いちじかん}___、バスが{来|こ}ない。~ここで___、{彼|かれ}は{来|こ}ないよ。
のむ~{薬|くすり}を___、{元気|げんき}にならない。~コーヒーを___、まだ{眠|ねむ}い。
はなす~{彼|かれ}と___、{気持|きも}ちは{変|か}わらないと思う。~{何度|なんど}___、{私|わたし}の{考|かんが}えを{分|わ}かってくれない。'''),
(23,'〜方 (method)','stem',['dictionary','te'],'Use the masu-stem + 方 to express a method.', '''
つかう~このアプリの___{方|かた}を{教|おし}えてください。~このパソコンの___{方|かた}が{分|わ}かりません。
おぼえる~{漢字|かんじ}の___{方|かた}を{教|おし}えてください。~{単語|たんご}のいい___{方|かた}はありますか。
つくる~この{料理|りょうり}の___{方|かた}が{分|わ}からない。~ケーキの___{方|かた}を{母|はは}に{教|おし}えてもらった。
かく~この{漢字|かんじ}の___{方|かた}を{忘|わす}れた。~{手紙|てがみ}の___{方|かた}を{先生|せんせい}に{聞|き}いた。
よむ~この{漢字|かんじ}の___{方|かた}が{難|むずか}しい。~この{名前|なまえ}の___{方|かた}を{教|おし}えてください。
いく~{駅|えき}への___{方|かた}を{教|おし}えてください。~{大学|だいがく}への___{方|かた}が{分|わ}からない。
およぐ~{魚|さかな}の___{方|かた}を{見|み}ていた。~{子供|こども}に___{方|かた}を{教|おし}えてあげた。
はなす~{彼|かれ}の___{方|かた}は{先生|せんせい}のようだ。~{彼女|かのじょ}の___{方|かた}はとても{分|わ}かりやすい。
はらう~お{金|かね}の___{方|かた}が{分|わ}からない。~このアプリでのお{金|かね}の___{方|かた}を{教|おし}えてください。
のる~{電車|でんしゃ}の___{方|かた}を{教|おし}えてください。~{日本|にほん}のバスの___{方|かた}が{分|わ}からなかった。'''),
]
# Add missing verbs used in curated contexts.
VERBS.update({'きく':('{聞|き}く','u'),'つかう':('{使|つか}う','u')})
for lesson,topic,form,distractors,exp,lines in conj_groups:
    for j,(key,p1,p2) in enumerate(rows(lines)):
        f=forms(key); a=f[form]; b=[f[k] for k in distractors]; options=list(dict.fromkeys([a,*b]))
        # Mostly binary; every third question can include a third option.
        options=options[:3 if j%3==0 else 2]
        accepted=[a]
        if form.startswith('cp') and f['shortcp'+form[2:]]!=a: accepted.append(f['shortcp'+form[2:]])
        add('conjugation_choice',lesson,topic,p1,accepted,exp,options,base=f['dictionary'])
        add('conjugation_typed',lesson,topic,p2,accepted,exp,base=f['dictionary'])
# Ten more conjugation pairs: adjectives, ことにする, のに, causative + giving,
# negative requests. These explicitly indicate the target grammatical structure.
extra='''
21~Adjective + する~テレビの{音|おと}をもう{少|すこ}し___してください。~{音|おと}を___してほしい。~{小|ちい}さい~{小|ちい}さく~{小|ちい}さい~{小|ちい}さに
21~Adjective + する~{水|みず}を___しなければいけません。~{家族|かぞく}を___してほしい。~{大切|たいせつ}だ~{大切|たいせつ}に~{大切|たいせつ}く~{大切|たいせつ}な
21~Adjective + する~{部屋|へや}を___してください。~{会議|かいぎ}の{部屋|へや}を___しておいた。~きれいだ~きれいに~きれいく~きれいな
21~〜ないでほしい~{友達|ともだち}に{約束|やくそく}を___ほしい。~{先生|せんせい}に{私|わたし}の{名前|なまえ}を___ほしい。~{忘|わす}れる~{忘|わす}れないで~{忘|わす}れなくて~{忘|わす}れて
22~Causative + てくれる~{親|おや}は{私|わたし}に{一人暮|ひとりぐ}らしを___くれた。~{先生|せんせい}は{私|わたし}に{自分|じぶん}で{研究|けんきゅう}を___くれた。~する~させて~して~されて
22~Causative + てもらう~{先生|せんせい}に{早|はや}く___もらった。~{社長|しゃちょう}に{今日|きょう}は{早|はや}く___もらった。~{帰|かえ}る~{帰|かえ}らせて~{帰|かえ}って~{帰|かえ}られて
22~〜のに (past fact)~{昨日|きのう}{約束|やくそく}を___のに、{彼|かれ}は{来|こ}なかった。~{先週|せんしゅう}{約束|やくそく}を___のに、{彼女|かのじょ}は{忘|わす}れていた。~する~した~して~すれば
23~〜ことにする (negative)~もっと{勉強|べんきょう}したいので、{試験|しけん}までゲームを___ことにした。~{早|はや}く{寝|ね}たいので、{夜|よる}はゲームを___ことにしている。~する~しない~しなくて~しなかった
23~〜ても (adjective)~いくら___も、{気|き}に{入|い}ったら{買|か}う。~どんなに___も、その{本|ほん}を{買|か}いたい。~{高|たか}い~{高|たか}くて~{高|たか}い~{高|たか}く
23~〜ても (na-adjective)~どんなに___も、{行|い}きます。~{交通|こうつう}が___も、この{大学|だいがく}に{通|かよ}うつもりです。~{不便|ふべん}だ~{不便|ふべん}で~{不便|ふべん}に~{不便|ふべん}だ
'''
for j,(l,t,p1,p2,base,a,b,c) in enumerate(rows(extra)):
    add('conjugation_choice',int(l),t,p1,a,'Apply the indicated grammar pattern to the supplied base form.',[a,b,c] if j%3==0 else [a,b],base=base)
    add('conjugation_typed',int(l),t,p2,a,'Apply the indicated grammar pattern to the supplied base form.',base=base)
# Translation prompts: grammar credit and semantic credit separately. Each
# semantic slot contains alternatives, not a single required exact sentence.
# All slots are deliberately short and ordered independently.
trans='''
21~Passive~While I was sleeping, my younger brother ate my cake.~{寝|ね}ている{間|あいだ}に、{弟|おとうと}にケーキを{食|た}べられました。~たべられ~ねているあいだに/ねていたあいだに;おとうとに;ケーキを
21~Passive~A thief stole my wallet while I was away.~{留守|るす}の{間|あいだ}に、どろぼうにさいふを{盗|ぬす}まれました。~ぬすまれ/とられ~るすのあいだに;どろぼうに;さいふを
21~Passive~Someone stepped on my foot on the train.~{電車|でんしゃ}の{中|なか}で、{足|あし}を{踏|ふ}まれました。~ふまれ~でんしゃで/でんしゃのなかで;あしを
21~Passive~I was praised by my teacher for my composition.~{先生|せんせい}に{作文|さくぶん}を{褒|ほ}められました。~ほめられ~せんせいに/せんせいから;さくぶんを
21~〜てある~A poster has been put up on the wall.~{壁|かべ}にポスターが{貼|は}ってあります。~はってある/はってあり~かべに;ポスターが/ポスターを
21~〜てある~A letter has been placed on the desk.~{机|つくえ}の{上|うえ}に{手紙|てがみ}が{置|お}いてあります。~おいてある/おいてあり~つくえのうえに/つくえに;てがみが/てがみを
21~〜間に~While my parents were away, it stopped raining.~{両親|りょうしん}が{留守|るす}の{間|あいだ}に、{雨|あめ}がやみました。~あいだに~りょうしんが/りょうしんの;るす;あめが;やんだ/やみました
21~Adjective + する~Please make the TV volume a little lower.~テレビの{音|おと}をもう{少|すこ}し{小|ちい}さくしてください。~ちいさくして~テレビ;おとを;すこし/もうちょっと;ください
21~〜てほしい~I want my friend to contact me every day.~{友達|ともだち}に{毎日|まいにち}{連絡|れんらく}してほしいです。~れんらくしてほしい~ともだちに;まいにち
21~〜ないでほしい~I want my parents not to give up on me.~{両親|りょうしん}に{私|わたし}のことをあきらめないでほしいです。~あきらめないでほしい~りょうしんに/おやに;わたしのことを/ぼくのことを/わたしを/ぼくを
22~Causative~My mother made my younger brother wash the dishes.~{母|はは}は{弟|おとうと}に{皿|さら}を{洗|あら}わせました。~あらわせ~ははは/おかあさんは/ははが;おとうとに;さらを/おさらを
22~Causative~The teacher made the students write kanji.~{先生|せんせい}は{学生|がくせい}に{漢字|かんじ}を{書|か}かせました。~かかせ~せんせいは/せんせいが;がくせいに;かんじを
22~Causative~My father let me drive the car.~{父|ちち}は{私|わたし}に{車|くるま}を{運転|うんてん}させてくれました。~うんてんさせてくれ~ちちは/おとうさんは/ちちが;くるまを
22~Causative + てもらう~My teacher let me go home early (use てもらう).~{先生|せんせい}に{早|はや}く{帰|かえ}らせてもらいました。~かえらせてもら~せんせいに;はやく
22~Causative + てくれる~My parents let me study abroad.~{両親|りょうしん}は{留学|りゅうがく}させてくれました。~りゅうがくさせてくれ~りょうしんは/りょうしんが/おやは/おやが
22~〜なさい~Do your homework before you play games. (Command)~ゲームをする{前|まえ}に{宿題|しゅくだい}をしなさい。~しなさい~ゲームをするまえに;しゅくだいを
22~〜ば~If you hurry, you will make it in time for class.~{急|いそ}げば、クラスに{間|ま}に{合|あ}います。~いそげば~クラスに/じゅぎょうに;まにあ
22~〜ば~If you practice every day, you will get better.~{毎日|まいにち}{練習|れんしゅう}すれば、{上手|じょうず}になります。~れんしゅうすれば~まいにち;じょうずになる/じょうずになります/うまくなる/うまくなります
22~〜のに~Even though I studied every day, I failed the exam.~{毎日|まいにち}{勉強|べんきょう}したのに、{試験|しけん}に{落|お}ちました。~べんきょうしたのに/べんきょうしていたのに~まいにち;しけんに/テストに;おちた/おちました/しっぱいした/しっぱいしました
22~〜のように~I want to be able to swim like a fish.~{魚|さかな}のように{泳|およ}げるようになりたいです。~さかなのように~およげる;なりたい
23~Causative-passive~When I was a child, my parents made me learn piano.~{子供|こども}のころ、{親|おや}にピアノを{習|なら}わされました。~ならわされ/ならわせられ~こどものころ/こどものとき/ちいさいころ;おやに/りょうしんに;ピアノを
23~Causative-passive~My boss made me work until late at night.~{社長|しゃちょう}に{夜|よる}{遅|おそ}くまで{働|はたら}かされました。~はたらかされ/はたらかせられ~しゃちょうに/てんちょうに;よるおそくまで/おそくまで
23~Causative-passive~My mother made me eat vegetables I disliked.~{母|はは}に{嫌|きら}いな{野菜|やさい}を{食|た}べさせられました。~たべさせられ~ははに/おかあさんに;きらいなやさいを/すきじゃないやさいを/すきではないやさいを
23~Causative-passive~I was made to carry heavy luggage by my older brother.~{兄|あに}に{重|おも}い{荷物|にもつ}を{持|も}たされました。~もたされ/もたせられ/はこばされ/はこばせられ~あにに/おにいさんに;おもいにもつを
23~Causative-passive~The teacher made me translate a long sentence.~{先生|せんせい}に{長|なが}い{文|ぶん}をほんやくさせられました。~ほんやくさせられ~せんせいに;ながいぶんを
23~〜ても~Even if it rains, I will go to school.~{雨|あめ}が{降|ふ}っても、{学校|がっこう}に{行|い}きます。~あめがふっても~がっこうに/がっこうへ;いく/いきます
23~〜ても~Even if it is expensive, I will buy it if I like it.~{高|たか}くても、{気|き}に{入|い}れば{買|か}います。~たかくても~きにいれば/きにいったら;かう/かいます
23~〜ことにする~I decided to stop playing games until the exam.~{試験|しけん}までゲームをしないことにしました。~しないことにした/しないことにしました~しけんまで/テストまで/しけんがおわるまで;ゲームを
23~〜ことにしている~I make it a rule to check messages before going to bed.~{寝|ね}る{前|まえ}にメッセージをチェックすることにしています。~チェックすることにしている/チェックすることにしています~ねるまえに;メッセージを
23~〜まで~I intend to stay in Japan until I graduate from university.~{大学|だいがく}を{卒業|そつぎょう}するまで、{日本|にほん}にいるつもりです。~そつぎょうするまで~だいがくを;にほんに;いるつもり/すむつもり/すんでいるつもり
23~〜までに~Please submit your homework by tomorrow.~{明日|あした}までに{宿題|しゅくだい}を{出|だ}してください。~あしたまでに~しゅくだいを;だしてください/ていしゅつしてください
23~〜方~Could you teach me how to use this app?~このアプリの{使|つか}い{方|かた}を{教|おし}えてくれませんか。~つかいかた~このアプリの/アプリの;おしえて
23~〜方~I do not know how to read this kanji.~この{漢字|かんじ}の{読|よ}み{方|かた}が{分|わ}かりません。~よみかた~このかんじの;わからない/わかりません
23~〜ことにしている~I make it a rule to contact my parents every Sunday.~{毎週|まいしゅう}{日曜日|にちようび}に{両親|りょうしん}に{連絡|れんらく}することにしています。~れんらくすることにしている/れんらくすることにしています~まいしゅうにちようび/まいにちようび;りょうしんに/おやに
'''
for l,t,p,a,g,slots in rows(trans):
    add('translation',int(l),t,p,a,'Compare the meaning, target grammar, particles and tense with the model answer.',rubric={'grammar':g.split('/'),'slots':[s.split('/') for s in slots.split(';')]},points=3)

# Corrections and alternate answers for naturally acceptable particles.
for q in bank:
    if q['kind']=='particle' and q['topic']=='てある':
        q['answers']=['が','を']; q['explanation']='が is the textbook result-state pattern. を is also possible with a transitive verb when emphasizing intentional preparation.'
    if q['kind']=='particle' and q['topic']=='違う・離れる':
        q['explanation']='違う uses と for a comparison.'
    if q['kind']=='particle' and q['topic']=='答える・心配': q['topic']='答える'; q['explanation']='答える takes に for the question.'
    if q['kind']=='particle' and q['topic']=='心配・びっくり': q['topic']='心配'; q['explanation']='心配だ takes が for the concern.'
    if q['kind']=='particle' and q['topic']=='準備・場所': q['explanation']='Use に for the place where something is put, inserted or written.'
    if q['kind']=='particle' and 'お{金|かね}をためるために' in q['prompt']: q['prompt']=q['prompt'].replace('ためるために','{貯|た}めるために')
    if q['kind']=='contrast' and 'たった{今|いま}{決|き}めた。' in q['prompt']: pass
    # Make comparisons unambiguous; an intentionally placed object may also be in a passive state.
    if q['kind']=='contrast' and '私|わたし}が{準備|じゅんび}しておいたんだ' in q['prompt']:
        q['options']=[q['answers'][0],'{置|お}いている']
    if q['kind']=='contrast' and 'テレビの{音|おと}' in q['prompt']: pass
    # Replace nonessential harder vocabulary with simpler words, without changing target grammar.
    q['prompt']=q['prompt'].replace('{本|ほん}','{書類|しょるい}').replace('{習慣|しゅうかん}','ルール').replace('{自然|しぜん}に','{風|かぜ}で').replace('{隠|かく}れていた','{逃|に}げた')
    if q['kind']=='contrast' and '電気|でんき}が{風|かぜ}で' in q['prompt']:
        q['prompt']='{誰|だれ}も{電気|でんき}を{消|け}していないのに、{電気|でんき}が___。'
    # In a grammar item where a character decides, avoid inviting an alternate tense.
    if q['kind']=='conjugation_typed' and 'まだ{眠|ねむ}い' in q['prompt']: pass

# A small subset of the dropdown conjugations also tests recognition of the
# correct Genki verb, instead of supplying its dictionary form.
vocab_variants=[
('conjugation_choice-002','{満員|まんいん}の{電車|でんしゃ}で{足|あし}を___ので、{痛|いた}かった。','{踏|ふ}まれた','{褒|ほ}められた','Foot + pain points to 踏む (step on), in the passive.'),
('conjugation_choice-006','かばんがない！ {留守|るす}の{間|あいだ}に、どろぼうに___ようだ。','{盗|ぬす}まれた','{包|つつ}まれた','The missing bag was stolen, not wrapped.'),
('conjugation_choice-009','せっかく{作|つく}ったケーキを{弟|おとうと}に___。','{食|た}べられた','{褒|ほ}められた','The speaker is upset that the cake was eaten.'),
('conjugation_choice-032','{会議|かいぎ}の{日|ひ}が{分|わ}かるように、{壁|かべ}にポスターが___あります。','{貼|は}って','{包|つつ}んで','A poster is put up (貼る), not wrapped (包む).'),
('conjugation_choice-041','{日本|にほん}に{着|つ}いたら、すぐホストファミリーに___ほしい。','{連絡|れんらく}して','{我慢|がまん}して','Contacting the host family uses 連絡する.'),
('conjugation_choice-051','___、{終電|しゅうでん}に{間|ま}に{合|あ}うかもしれない。もう{時間|じかん}がないよ。','{急|いそ}げば','{休|やす}めば','Hurrying rather than resting may help you catch the last train.'),
('conjugation_choice-054','{財布|さいふ}を{盗|ぬす}まれたら、すぐ{警察|けいさつ}に___ほうがいい。','{連絡|れんらく}した','{同情|どうじょう}した','Contact the police rather than sympathizing with them.'),
('conjugation_choice-081','このアプリの___{方|かた}を{教|おし}えてください。メッセージを{送|おく}りたいんです。','{使|つか}い','{洗|あら}い','The method of using an app is 使い方.')]
for q in bank:
    if q['id']=='particle-040':
        q['answers']=['と','から'];q['explanation']='The point of separation can be marked with と or から.'
    for ident,prompt,a,b,exp in vocab_variants:
        if q['id']==ident:
            q['prompt']=prompt;q['answers']=[a];q['options']=[a,b];q.pop('base',None)
            q['explanation']={'conjugation_choice-002':'The passive of the verb meaning to step on fits the painful event.', 'conjugation_choice-032':'A poster is put up, not wrapped.', 'conjugation_choice-041':'Contacting the host family fits the context.', 'conjugation_choice-081':'Choose the stem of the verb meaning to use.'}.get(ident,exp)
# Avoid rare or unnecessary wording in these items.
for q in bank:
    q['prompt']=q['prompt'].replace('{満員|まんいん}の','').replace('せっかく','')

# Ensure all Japanese display text is ruby-annotated, including topic labels.
# Topic strings are English metadata except these well-known annotated patterns.
readings={'世話':'せわ','同情':'どうじょう','我慢':'がまん','気':'き','入':'い','顔':'かお','違':'ちが','離':'はな','間':'あいだ','合':'あ','翻訳':'ほんやく','連絡':'れんらく','受':'う','身':'み','使役':'しえき','答':'こた','心配':'しんぱい','準備':'じゅんび','場所':'ばしょ','方':'かた'}
# Handle fixed expressions with contextual readings (間に合う = まにあう).
for q in bank:
    topic=q['topic'].replace('間に合う','{間|ま}に{合|あ}う')
    if topic==q['topic']:
        topic=re.sub('|'.join(sorted(readings,key=len,reverse=True)),lambda m:'{'+m[0]+'|'+readings[m[0]]+'}',topic)
    q['topic']=topic
    for field in ['prompt','base']:
        if field in q:
            # Annotated source has no unmarked kanji; patch a handful of legacy strings.
            q[field]=q[field].replace('と思う','と{思|おも}う')
    # make gloss text English-only where an unannotated Japanese term appears
    # UI handles explanations by the same ruby renderer, with fixed annotations below.
    q['explanation']=re.sub(r'気に入る|同情する|我慢|離れる|違う|答える|心配|間に合う|間に|間|方|世話',lambda m:{'気に入る':'{気|き}に{入|い}る','同情する':'{同情|どうじょう}する','我慢':'{我慢|がまん}','離れる':'{離|はな}れる','違う':'{違|ちが}う','答える':'{答|こた}える','心配':'{心配|しんぱい}','間に合う':'{間|ま}に{合|あ}う','間に':'{間|あいだ}に','間':'{間|あいだ}','方':'{方|かた}','世話':'{世話|せわ}'}[m[0]],q['explanation'])

# Multi-blank particle sentences, including adaptations of Quiz 11 (L21-1).
# Each blank has its own set of valid answers and is worth one point.
for l,topic,prompt,a,b,exp in rows("""
21~Placement~このポスター___ドア___{貼|は}ってください。~を~に~Mark the object with を and the surface with に.
21~Comparison~{母|はは}は{私|わたし}___{弟|おとうと}___{比|くら}べて、よく{私|わたし}の{文句|もんく}を{言|い}う。~と/を~を/と~The two compared people take と and を, in either order. The pair must contain one of each.
21~Passive~{昨日|きのう}、どろぼう___さいふ___{盗|ぬす}まれた。~に~を~Mark the passive agent with に and the stolen object with を.
21~Placement~{会議|かいぎ}のために、{机|つくえ}の{上|うえ}___{書類|しょるい}___{置|お}いてください。~に~を~Mark the location with に and the object with を.
21~Passive~{電車|でんしゃ}___{知|し}らない{人|ひと}に{足|あし}___{踏|ふ}まれた。~で~を~Mark the place of the event with で and the affected object with を.
21~てある~{部屋|へや}のドア___{名前|なまえ}___{書|か}いてあります。~に~が/を~Mark the surface with に; が or を can be used for the prepared object.
21~てほしい~{弟|おとうと}___{部屋|へや}___もっときれいにしてほしい。~に~を~The requested actor takes に and the affected object takes を.
21~Passive~{公園|こうえん}___{蚊|か}___{刺|さ}されてしまった。~で~に~The location takes で; the passive agent takes に.
22~Causative~{先生|せんせい}は{学生|がくせい}___{長|なが}い{文|ぶん}___{書|か}かせた。~に~を~A transitive causative marks the causee with に and object with を.
22~Translation~この{手紙|てがみ}___{日本語|にほんご}___ほんやくしてください。~を~に~The source object takes を; the target language takes に.
22~Causative~{母|はは}は{妹|いもうと}___{野菜|やさい}___{食|た}べさせた。~に~を~The causee takes に; the food takes を.
22~Causative + てもらう~{先生|せんせい}___{授業|じゅぎょう}___{早|はや}く{帰|かえ}らせてもらった。~に~から~The person granting permission takes に; the starting point takes から.
22~Causative~{親|おや}は{子供|こども}___ピアノ___{習|なら}わせた。~に~を~A transitive causative marks the causee with に and the object with を.
22~Conditional~{駅|えき}___タクシー___{乗|の}れば、{間|ま}に{合|あ}うかもしれない。~で~に~The place of boarding takes で; the vehicle takes に.
23~Causative-passive~{子供|こども}のころ、{父|ちち}___{車|くるま}___{洗|あら}わされた。~に~を~The person forcing the action takes に; the object takes を.
23~Care~{両親|りょうしん}が{留守|るす}の{間|あいだ}、ねこ___{世話|せわ}___した。~の~を~The dependent noun takes の; the object of する takes を.
23~Comparison and preference~{妹|いもうと}___{違|ちが}って、{私|わたし}は{今|いま}の{家|いえ}___{気|き}に{入|い}っている。~と~が/を~The comparison takes と; either が or を may mark the thing liked.
23~Causative-passive~バイト___{店長|てんちょう}___{夜|よる}{遅|おそ}くまで{働|はたら}かされた。~で~に~The work setting takes で and the coercing agent takes に.
23~Notice~かばん___ないこと___{気|き}がついた。~が~に~The missing thing takes が and what you notice takes に.
23~Causative-passive~{兄|あに}___{重|おも}い{荷物|にもつ}___{持|も}たされた。~に~を~The coercing agent takes に and the carried object takes を.
"""):
    add('particle',int(l),topic,prompt,[a.split('/')[0],b.split('/')[0]],exp,blankAnswers=[a.split('/'),b.split('/')],points=2)
    if topic=='Comparison': bank[-1]['answerPairs']=[['と','を'],['を','と']]
# English sentence only; grammar cues are supplied separately by the UI.
for q in bank:
    if q['kind']=='translation':
        q['prompt']=re.sub(r'\s*\([^)]*\)\.?$', '.', q['prompt']) if '(' in q['prompt'] else q['prompt']
    if q['id']=='conjugation_typed-022': q['prompt']='{昨日|きのう}、{妹|いもうと}は{父|ちち}に{車|くるま}を___。'

# Mark kana-only form alternatives and assert data invariants.
from collections import Counter
counts=Counter(q['kind'] for q in bank)
print(counts)
for kind in ('particle','contrast','conjugation_choice','conjugation_typed'): assert counts[kind]==(120 if kind=='particle' else 100),(kind,counts[kind])
assert len(set(q['id'] for q in bank))==len(bank)
for q in bank:
    if q['kind']!='translation': assert q['prompt'].count('___')==len(q.get('blankAnswers',[q['answers']])),q['id']
    if 'options' in q: assert len(set(q['options']))==len(q['options']) and q['answers'][0] in q['options'],q['id']
    for s in [q['topic'],q['prompt'],q['explanation'],q.get('base',''),*q['answers'],*q.get('options',[])]:
        plain=re.sub(r'\{[^{}|]+\|[^{}|]+\}','',s)
        assert not re.search(r'[\u3400-\u9fff々]',plain), (q['id'],plain)
(ROOT/'data'/'questions.json').write_text(json.dumps(bank,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
