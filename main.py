from config import Logger
import logging
from database import DatabaseHandler
import os
from concurrent.futures import ThreadPoolExecutor , as_completed
from monitor import WebsiteMonitor
import click

from ai_handler import AiFactory


logger =logging.getLogger('main')

@click.group()
def cli():
    pass

def getUrls(fileName)->list:
    urlsToVisit =[]
    path = os.path.join(os.getcwd(),fileName)
    if os.path.exists(path):  
        with open(fileName,'r',encoding='UTF-8') as file:
            lines = file.readlines()
            for line in lines:
                line = line.strip()
                urlsToVisit.append(line)
                logger.info("Wyciagnieto liste url do przetworzenia")
            return urlsToVisit
    logger.error(f"Nie znaleziono pliku: {path}")
    return []

urls = getUrls('baseUrlsList.txt')

def processUrls(url):
    monitor = WebsiteMonitor(url)
    return monitor.makeResponseObject()

@click.command()
def init_db():
    dbHandler = DatabaseHandler('baza','katalog logów')
    dbHandler.create_tables()
    click.echo("Baza zaincjalizopwana")

@click.command()
@click.option('--file',default='baseUrlsList.txt',help='Pliki z adresami')
@click.option('--ai-mode',default='light',help='Tryb AI: manual, pro, light')
def check(file,ai_mode):
    dbHandler = DatabaseHandler('baza', 'katalog logów')
    urls = getUrls(file)

    if urls:
        with ThreadPoolExecutor(max_workers=1) as executor:
            future_to_url = {executor.submit(processUrls, url): url for url in urls}

            for future in as_completed(future_to_url):
                url = future_to_url[future]

                try:
                    result = future.result()

                    if result:
                        log_id = dbHandler.insert_result(result)

                        if log_id and result.statusCode ==200:
                            dbHandler.insert_rag_chunks(log_id,mode=ai_mode)

                        click.echo(f"Zapisano: {url}") 
                except Exception as e:
                    click.echo(f"Błąd krytyczny wątku dla {url}: {e}")
@click.command()
@click.argument('query')   
@click.option('--limit',default=3,help='Ile wyników pokazać')     
@click.option('--ai-mode',default='light',help='Tryb AI: musi być taki sam jak przy check!')    
def ask(query,limit,ai_mode):

    context=''

    dbHandler =DatabaseHandler('baza','logi')

    ai = AiFactory.getHandler(ai_mode)

    if not hasattr(ai, 'model') and ai_mode != 'manual': 
         click.echo("Nie udało się załadować modelu AI.")
         return
    
    click.echo("Analizuję pytanie")
    question_vector = ai.get_embedding(query)

    results = dbHandler.search_rag(question_vector,limit=limit)
    numRes = len(results)
    if results:
        click.echo(f" Znaleziono {numRes} pasujących fragmentów")
        for  text in results:
          context+=text[0]+ "\n\n"

        prompt = f"""
        Jesteś pomocnym asystentem AI. Odpowiedz na pytanie użytkownika, opierając się TYLKO na poniższych fragmentach tekstu. Jeśli nie ma w nich odpowiedzi, powiedz "Nie wiem".

        Fragmenty wiedzy:
        {context}

        Pytanie użytkownika:
        {query}

        Twoja odpowiedź:
        """
        click.echo("Generuję odpowiedź (może chwilę potrwać)...")

        resposne_ai = ai.generate_response(prompt)
        click.echo("\n--- ODPOWIEDŹ SZTUCZNEJ INTELIGENCJI ---")
        click.echo(resposne_ai)
        click.echo("----------------------------------------")


    else:
        click.echo("Nic sensownego nie znaleziono.")




@click.command()
def show():
    dbHandler = DatabaseHandler('baza', 'katalog logów')
    dbHandler.showContent()

cli.add_command(init_db)
cli.add_command(check)
cli.add_command(show)
cli.add_command(ask)

if __name__ == '__main__':
    cli()