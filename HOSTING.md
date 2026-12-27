# Covil PDF — como hospedar de graça

O Covil PDF já está pronto para publicar: usa a porta da variável `PORT`
(exigida pelos serviços gratuitos), servidor de produção (Gunicorn), limite
de upload de 20 MB e **não salva dados** — cada arquivo enviado é apagado
após a conversão, o que combina com os discos temporários dos planos gratuitos.

Arquivos para enviar: `app.py`, `converter.py`, `resume_templates.py`,
`templates/`, `static/`, `requirements.txt`, `Procfile`.
(Não envie `uploads/`, `output/` nem `__pycache__/` — já estão no `.gitignore`.)

---

## Opção 1 (recomendada): Render — grátis, com HTTPS

1. Crie um repositório no GitHub e suba esta pasta (`curriculo_app`) — pode ser
   pelo GitHub Desktop ou com `git init` / `git add .` / `git commit` / `git push`.
2. Em [render.com](https://render.com), crie a conta e clique em
   **New → Web Service**, conectando o repositório.
3. Preencha:
   - **Name:** `covil-pdf` → seu endereço será `covil-pdf.onrender.com`
   - **Region:** a mais próxima disponível
   - **Branch:** `main`
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
   - **Instance Type / Plan:** Free
4. Clique em **Create Web Service** e aguarde o deploy (alguns minutos).
   Pronto: o site fica no ar com endereço `https://...onrender.com`.

**Limitações do plano grátis do Render:** o serviço *dorme* após ~15 minutos
sem visitas e leva ~1 minuto para acordar na próxima visita (750 horas
gratuitas/mês). Os arquivos temporários somem ao dormir/reiniciar — sem
problema aqui, pois o Covil PDF não guarda currículos nem uploads.

## Opção 2: PythonAnywhere — grátis, sem dormir

1. Crie a conta gratuita (Beginner) em [pythonanywhere.com](https://www.pythonanywhere.com)
   e confirme o e-mail. Seu endereço será `seunome.pythonanywhere.com`.
2. Na aba **Files**, envie um `.zip` desta pasta e extraia (ex.: em `~/covil_pdf`).
3. Abra um **Bash console** e instale as dependências:
   ```bash
   cd ~/covil_pdf
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
4. Na aba **Web**, crie um web app manual e edite o arquivo WSGI indicado,
   deixando assim (troque `seunome`):
   ```python
   import sys
   path = '/home/seunome/covil_pdf'
   if path not in sys.path:
       sys.path.insert(0, path)
   from app import app as application
   ```
5. No campo **Virtualenv**, informe `/home/seunome/venv` e clique em **Reload**.

**Limitações do plano grátis:** 1 app, 512 MB de disco, 1 requisição por vez
e o app precisa ser **renovado a cada mês** com um clique (nada é apagado).
O endereço é o subdomínio deles (domínio próprio só no plano pago).

## E os outros serviços?

- **Railway:** tem crédito de teste de US$ 5 por 30 dias e depois só US$ 1/mês —
  não sustenta um site Flask ligado o mês todo de graça.
- **Fly.io:** voltou a ter plano com US$ 5/mês de uso, mas exige cartão de
  crédito e, se passar do limite, cobra o mês inteiro — risco de fatura.

## Domínio próprio

Os subdomínios (`*.onrender.com` / `*.pythonanywhere.com`) são grátis.
Um domínio seu (ex.: `covilpdf.com.br`) é cobrado à parte, uma vez por ano,
no registro (ex.: Registro.br). No Render dá para ligar o domínio no plano grátis.

## 📱 Celular

O layout já é responsivo: abaixo de ~720px tudo vira uma coluna, os modelos
empilham e os botões ocupam a largura da tela. No celular, tocar na área de
upload abre o seletor de arquivos (o “arrastar” é só para computador).
Arquivos muito grandes podem demorar mais em plano grátis — o limite é 20 MB.
