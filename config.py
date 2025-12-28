import logging.config
import logging
import os
from pathlib import Path

class Logger():

    @staticmethod
    def getLoggerFolder(nameOfLoggingFolder:str = None)-> Path:

        current_dir = Path.cwd()
        if nameOfLoggingFolder == None:
            nameOfLoggingFolder = 'loggs_folder'
        pathToLoggingFolder = current_dir / nameOfLoggingFolder
        pathToLoggingFolder.mkdir(parents=True,exist_ok=True)

        return pathToLoggingFolder

    def setupLogger(self,nameOfLoggingFolder:str = None):
        folderPath= self.getLoggerFolder(nameOfLoggingFolder)
        logFileName = 'app.log'
        folderPath = folderPath  / logFileName

        loogging_config = {
            'version': 1,
            'disable_existing_loggers': False,

            # FORMATTERS - Jak logi mają wyglądać
            'formatters': {
                'standard': {
                    'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
                    'datefmt': '%Y-%m-%d %H:%M:%S'
                },
                'simple': {
                    'format': '%(levelname)s: %(message)s'
                }
            },

            # HANDLERS - Gdzie logi mają trafiać
            'handlers': {
                # Handler 1: Zapis do pliku (FileHandler)
                'file': {
                    'class': 'logging.FileHandler',
                    'filename': str(folderPath), # Tu podajemy naszą ścieżkę!
                    'formatter': 'standard',
                    'encoding': 'utf8',
                    'mode': 'a', # 'a' = append (dopisuj), 'w' = write (nadpisuj co start)
                },
                # Handler 2: Wypisanie na ekran (StreamHandler)
                'stream-main': {
                    'class': 'logging.StreamHandler',
                    'formatter': 'simple',
                    'stream': 'ext://sys.stdout' # Standardowe wyjście konsoli
                }
            },

            # LOGGERS - Spinamy to w całość (Twój fragment)
            'loggers': {
                'main': {  # To jest nazwa loggera, której użyjesz w kodzie
                    'level': 'DEBUG',
                    'handlers': ['file', 'stream-main'], # Używamy obu powyższych
                    'propagate': False,
                }
            }
        }

        logging.config.dictConfig(loogging_config)


if __name__ == '__main__':
    logger = Logger()
    name = "loggs"
    # path_ = logger.getLoggerFolder(name)

    setupLogger = logger.setupLogger(name)
    
    mainLogger = logging.getLogger('main')
    mainLogger.debug("To jest wiadomość techniczna (trafi do pliku)")
    mainLogger.info("Program wystartował poprawnie (trafi do pliku i na ekran)")
    mainLogger.error("Ups! Coś poszło nie tak (trafi do pliku i na ekran)")

