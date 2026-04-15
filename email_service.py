import win32com.client as win32
from datetime import datetime
import os
from config import MODO_PRODUCAO, EMAIL_COLOG, DESTINATARIOS

def criar_email(html_email):

    outlook = win32.gencache.EnsureDispatch("Outlook.Application")
    session = outlook.Session

    mail = outlook.CreateItem(0)

    # =========================================================
    # REMETENTE (VERSÃO SEGURA PRA GITHUB)
    # =========================================================
    if MODO_PRODUCAO:
        email_remetente = EMAIL_COLOG
    else:
        email_remetente = "contato@empresa.com"

    conta_encontrada = False

    for i in range(1, session.Accounts.Count + 1):
        acc = session.Accounts.Item(i)

        print("📌 Conta encontrada:", acc.SmtpAddress)

        if acc.SmtpAddress.lower() == email_remetente.lower():
            mail.SendUsingAccount = acc
            conta_encontrada = True
            print("✅ Remetente configurado:", email_remetente)
            break

    if not conta_encontrada:
        print("⚠️ Usando conta padrão do Outlook")

        try:
            mail.SentOnBehalfOfName = email_remetente
            print("✅ Tentando enviar em nome de:", email_remetente)
        except:
            pass

    # =========================================================
    # DESTINATÁRIOS
    # =========================================================
    if MODO_PRODUCAO:
        destinatarios = DESTINATARIOS
    else:
        destinatarios = ["usuario@empresa.com"]

    mail.To = ";".join(destinatarios)

    # =========================================================
    # ASSUNTO
    # =========================================================
    hoje_txt = datetime.now().strftime("%d/%m/%Y")
    mail.Subject = f"Clipping DOU - {hoje_txt}"

    # =========================================================
    # LOGO
    # =========================================================
    pasta = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(pasta, "logo_mpa.png")

    if not os.path.exists(logo_path):
        raise FileNotFoundError("❌ logo_mpa.png não encontrado na pasta do script")

    anexo = mail.Attachments.Add(logo_path)
    anexo.PropertyAccessor.SetProperty(
        "http://schemas.microsoft.com/mapi/proptag/0x3712001F",
        "logo_mpa"
    )

    # =========================================================
    # CORPO
    # =========================================================
    mail.HTMLBody = html_email

    return mail


def enviar_email(blocos_html):
    html_conteudo = "".join(blocos_html)

    html_email = f"""
    <html>
    <body style="font-family:Calibri, Arial; font-size:12pt">

        <img src="cid:logo_mpa" width="900"><br><br>
    

        {html_conteudo}

        <br><br>

        <p>
        Atenciosamente,<br><br>
        Coordenação<br>
        Secretária<br>
        Orgão
        </p>

    </body>
    </html>
    """

    mail = criar_email(html_email)

    # 🔥 MODO TESTE
    mail.Display()

    # 🔥 PRODUÇÃO (depois você ativa)
    # mail.Send()