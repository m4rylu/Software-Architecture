import logging
import asyncio
import aiocoap.resource as resource
import aiocoap

# Questo serve per vedere i messaggi scorrere sullo schermo
logging.basicConfig(level=logging.INFO)


# Questa classe gestisce i dati che arrivano
class WeatherDataResource(resource.Resource):
    async def render_put(self, request):
        # Leggiamo il "pacco" (payload) inviato dal sensore
        payload = request.payload.decode('utf-8')
        print(f"--- DATI RICEVUTI ---")
        print(f"Contenuto: {payload}")

        # Rispondiamo al sensore che è tutto okay (Codice 2.04 Changed)
        return aiocoap.Message(code=aiocoap.CHANGED, payload=b"Dati salvati!")


async def main():
    # Creiamo il "sito" CoAP
    root = resource.Site()

    # Diciamo al server che se qualcuno scrive a /data/ riceve i dati
    root.add_resource(['data'], WeatherDataResource())

    # Avviamo il server sulla porta standard CoAP (5683)
    await aiocoap.Context.create_server_context(root, bind=('0.0.0.0', 5683))

    # Lo teniamo acceso per sempre
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())