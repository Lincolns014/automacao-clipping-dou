from coleta import coletar_noticias
from email_service import enviar_email

def main():
    print("🚀 Iniciando...")

    noticias = coletar_noticias()

    print(f"📊 Total: {len(noticias)}")

    enviar_email(noticias)

if __name__ == "__main__":
    main()