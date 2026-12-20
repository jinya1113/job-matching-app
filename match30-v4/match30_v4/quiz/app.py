"""Shiny for Python の入口。shiny run match30_v4/quiz/app.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from shiny import App, reactive, ui
from match30_v4.quiz.scoring import evaluate
from match30_v4.quiz.build import content

app_ui = ui.page_fluid(ui.HTML(content(server=True)), title="しごと日和 | 30職種の適職診断", lang="ja")

def server(input,output,session):
    @reactive.effect
    @reactive.event(input.quiz_answers)
    async def handle():
        request=input.quiz_answers()
        if not isinstance(request,dict):return
        payload={'seq':request.get('seq')}
        try:
            # 質問経路と順位はサーバー側で再計算。クライアントから得点は受け取らない。
            ans=request['answers']
            if not isinstance(ans,(list,tuple)) or not 30<=len(ans)<=35:raise ValueError()
            state=evaluate(ans)
            payload['state']={'next':state['next'],'x':state['axes'],'hold':state['hold'],
                              'scores':{r['id']:r['score'] for r in state['ranked']}}
        except (KeyError,ValueError,TypeError):
            payload['error']=True
        await session.send_custom_message('quiz_state',payload)
app=App(app_ui,server)
