import logging
from extract import extract, ROOT
from transform import transform
from load import load

def main():
    (ROOT/'logs').mkdir(exist_ok=True)
    logging.basicConfig(filename=ROOT/'logs/etl.log', level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s', filemode='w', force=True)
    try:
        load(transform(extract()))
        logging.info('ETL completado')
    except Exception:
        logging.exception('Error en ETL')
        raise
if __name__ == '__main__':
    main()
