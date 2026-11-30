from database.parco_DAO import ParcoDAO
from database.escursione_DAO import EscursioneDAO
from database.punto_interesse_DAO import PuntoInteresseDAO
from database.Punto_escursione_DAO import Punto_escursione_DAO
from database.DB_connect import DBConnect

class Model:
    def __init__(self):
        self.escursioni_map = {} # Mappa ID escursione -> oggetti Escursione
        self.punti_interesse_map = {} # Mappa ID punto di interesse -> oggetti PuntoInteresse

        self._pacchetto_ottimo = []
        self._valore_ottimo: int = -1
        self._costo = 0

        # TODO: Aggiungere eventuali altri attributi

        #Questi sono stati caricati da me
        self._escursioni_parco =[]
        self._max_giorni= None
        self._max_budget= None


        # Caricamento
        self.load_escursioni()
        self.load_punti_interesse()
        self.load_relazioni()

    @staticmethod
    def load_parchi():
        """ Restituisce tutti i parchi disponibili """
        return ParcoDAO.get_parchi()

    def load_escursioni(self):
        """ Carica tutte le escursioni in un dizionario [id: Escursione]"""
        self.escursioni_map = EscursioneDAO.get_escursioni()


    def load_punti_interesse(self):
        """ Carica tutti i punti di interesse in un dizionario [id: PuntoInteresse]"""
        self.punti_interesse_map = PuntoInteresseDAO.get_punti_interesse()

    def load_relazioni(self):
        """
            Interroga il database per ottenere tutte le relazioni fra escursioni e punti di interesse e salvarle nelle strutture dati
            Collega escursione <-> punti di interesse.
            --> Ogni Escursione ha un set di PuntoInteresse.
            --> Ogni PuntoInteresse ha un set di Escursioni.
        """
        # TODO
        self.lista_relazioni = Punto_escursione_DAO.get_punti_escursione()

        for n in self.escursioni_map:

            print(self.escursioni_map[n].punti_interesse)

            for l in self.lista_relazioni:

                if n == l[0]:
                    self.escursioni_map[n].punti_interesse.add(self.punti_interesse_map[l[1]])
                    self.punti_interesse_map[l[1]].escursioni.add(self.escursioni_map[n])





    def genera_pacchetto(self, id_parco: str, max_giorni: int = None, max_budget: float = None):
        """
        Calcola il pacchetto di escursioni ottimale per un parco rispettando i vincoli di durata, budget e punti di interesse unici.
        :param id_parco: id del parco
        :param max_giorni: numero massimo di giorni (può essere None --> nessun limite)
        :param max_budget: costo massimo del pacchetto (può essere None --> nessun limite)

        :return: self._pacchetto_ottimo (una lista di oggetti Escursione)
        :return: self._costo (il costo del pacchetto)
        :return: self._valore_ottimo (il voto complessivo dei visitatori per il pacchetto)
        """
        self._pacchetto_ottimo = []
        self._costo = 0
        self._max=max_budget
        self._valore_ottimo = -1
        self._max_giorni=max_giorni
        self._id_parco = id_parco
        self._escursioni_parco = self._get_escursioni_parco(id_parco)
        # TODO

        self._ricorsione(0,[],0,0,0,set())
        print(self._pacchetto_ottimo)
        return self._pacchetto_ottimo, self._costo, self._valore_ottimo

    def _ricorsione(self, start_index: int, pacchetto_parziale: list, durata_corrente: int, costo_corrente: float,
                    valore_corrente: int, punti_usati: set):
        """ Algoritmo di ricorsione che deve trovare il pacchetto che massimizza il voto complessivo dei visitatori"""

        # ogni pacchetto parziale è valido: se è migliore, lo salvo
        if valore_corrente > self._valore_ottimo:
            self._valore_ottimo = valore_corrente
            self._pacchetto_ottimo = list(pacchetto_parziale)
            self._costo = costo_corrente

        for indice, escursione in enumerate(self.escursioni_map.values()):

            # salto le escursioni già considerate (evita i doppioni)
            if indice < start_index:
                continue

            # solo le escursioni del parco scelto
            if escursione.id_parco != self._id_parco:
                continue

            giorni = durata_corrente + escursione.durata_giorni
            nuovo_costo = costo_corrente + escursione.costo

            # vincoli
            if self._max_giorni is not None and giorni > self._max_giorni:
                continue
            if self._max is not None and nuovo_costo > self._max:
                continue
            if escursione.punti_interesse & punti_usati:
                continue

            # voto dell'escursione: somma su tutti i suoi punti
            voto = sum(p.voto_visitatori for p in escursione.punti_interesse)

            # scelgo
            pacchetto_parziale.append(escursione)
            punti_usati.update(escursione.punti_interesse)

            self._ricorsione(indice + 1, pacchetto_parziale, giorni, nuovo_costo,
                             valore_corrente + voto, punti_usati)

            # torno indietro (backtracking)
            pacchetto_parziale.pop()
            punti_usati.difference_update(escursione.punti_interesse)


    def _get_escursioni_parco(self,id_parco:str):
       result=[]
       for e in self.escursioni_map.values():
           if e.id_parco == id_parco:
               result.append(e)
       return result

