from database.DB_connect import DBConnect


class Punto_escursione_DAO:
    @staticmethod
    def get_punti_escursione():
        cnx = DBConnect.get_connection()
        diz=[]
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor()
        query = """ SELECT * FROM escursione_punto_interesse"""
        try:
            cursor.execute(query)
            for row in cursor:
                diz.append(list(row))




        except Exception as e:
            print(f"Errore durante la query get_punti_interesse: {e}")

        finally:
            cursor.close()
            cnx.close()

        return diz


