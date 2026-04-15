from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import time
import urllib.parse
from config import PESQUISA, ESPERA_POS_BUSCA, CHROMEDRIVER_PATH


def coletar_noticias():

    print("🚀 Abrindo Chrome...")
    service = Service(CHROMEDRIVER_PATH)

    opt = Options()
    opt.add_argument("--start-maximized")
    opt.add_argument("--disable-notifications")
    opt.add_argument("--disable-popup-blocking")

    driver = webdriver.Chrome(service=service, options=opt)
    wait = WebDriverWait(driver, 60)

    # =============================
    # ABRE BUSCA
    # =============================
    hoje = datetime.now()
    data_br = hoje.strftime("%d/%m/%Y")
    timestamp = int(hoje.timestamp() * 1000)

    params = {
        "q": f'"{PESQUISA}"',
        "s": "todos",  # mantém igual ao seu
        "exactDate": "personalizado",
        "sortType": "0",
        "delta": "20",
        "currentPage": "1",
        "score": "0",
        "publishFrom": data_br,
        "publishTo": data_br,
        "displayDate": timestamp
    }

    url = "https://www.in.gov.br/consulta/-/buscar/dou?" + urllib.parse.urlencode(params)

    driver.get(url)

    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(3)

    # =============================
    # FILTROS (IGUAL AO SEU)
    # =============================
    campo_busca = wait.until(
        EC.presence_of_element_located((By.XPATH, "//input[@type='text']"))
    )
    campo_busca.clear()
    campo_busca.send_keys(PESQUISA)
    time.sleep(1)

    def preencher_data(label_texto, valor):
        try:
            campo = driver.find_element(
                By.XPATH,
                f"//label[contains(.,'{label_texto}')]/following::input[1]"
            )
            campo.clear()
            campo.send_keys(valor)
        except:
            pass

    hoje_txt = datetime.now().strftime("%d/%m/%Y")
    preencher_data("De", hoje_txt)
    preencher_data("Até", hoje_txt)

    def marcar_secao(texto):
        try:
            checkbox = driver.find_element(
                By.XPATH,
                f"//label[contains(.,'{texto}')]/input[@type='checkbox']"
            )
            driver.execute_script("arguments[0].click();", checkbox)
        except:
            pass

    marcar_secao("Seção 1")
    marcar_secao("Seção 2")
    marcar_secao("Seção 3")

    # clicar buscar
    try:
        botao = driver.find_element(
            By.XPATH,
            "//button[contains(.,'Pesquisar') or contains(.,'Buscar')]"
        )
        driver.execute_script("arguments[0].click();", botao)
    except:
        botao = driver.find_element(By.XPATH, "//*[@type='submit']")
        driver.execute_script("arguments[0].click();", botao)

    time.sleep(ESPERA_POS_BUSCA)

    # =============================
    # COLETA (IGUAL AO SEU)
    # =============================
    links_unicos = set()
    blocos_html = []

    def ir_para_pagina(numero):
        xpath = f"//button[@id='{numero}btn' or contains(@onclick,'updatePage({numero})')]"
        botao = wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", botao)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", botao)
        time.sleep(3)

    def coletar_pagina(pagina_num):
        print(f"📄 Página {pagina_num}")

        wait.until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(@href,'/web/dou/-/')]"))
        )
        time.sleep(2)

        links = driver.find_elements(By.XPATH, "//a[contains(@href,'/web/dou/-/')]")

        blocos_pagina = []

        for a in links:
            link = a.get_attribute("href")
            titulo = a.text.strip()

            if not link or link in links_unicos:
                continue

            links_unicos.add(link)

            try:
                container = a.find_element(By.XPATH, "./ancestor::div[2]")
                texto = container.text.strip()
            except:
                texto = ""

            bloco = f"""
            <div style="margin-bottom:18px;">
                <p style="margin:0; font-size:11pt; color:#666;">
                    {texto.replace("\n","<br>")}
                </p>
                <p style="margin:6px 0;">
                    <a href="{link}" style="color:#0B3D91; font-weight:bold; font-size:12pt; text-decoration:none;">
                        {titulo}
                    </a>
                </p>
                <hr style="border:0; border-top:1px solid #ddd;">
            </div>
            """

            blocos_pagina.append(bloco)

        blocos_html.append("".join(blocos_pagina))

    # EXECUÇÃO IGUAL
    coletar_pagina(1)

    pagina = 1

    while True:
        coletar_pagina(pagina)

        try:
            ir_para_pagina(pagina + 1)
            pagina += 1
        except:
            print("✅ Fim das páginas")
            break

    driver.quit()

    return blocos_html