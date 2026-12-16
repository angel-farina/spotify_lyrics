import requests
import re
import unicodedata


class LyricsClient:

    BASE_URL = "https://lrclib.net/api"

    def __init__(self):

        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "SpotifyLyricsOverlay/2.1"
        })

    @staticmethod
    def normalize(text):

        text = unicodedata.normalize("NFKD", text.lower())

        text = "".join(
            char for char in text
            if not unicodedata.combining(char)
        )

        return re.sub(r"[^a-z0-9]", "", text)

    def parse_synced_lyrics(self, lyrics):

        if not lyrics:
            return []

        result = []

        pattern = re.compile(
            r"\[(\d{1,2}):(\d{2})(?:[.:](\d{1,3}))?\]"
        )

        for line in lyrics.splitlines():

            matches = list(pattern.finditer(line))

            if not matches:
                continue

            text = pattern.sub("", line).strip()

            for match in matches:

                minutes = int(match.group(1))
                seconds = int(match.group(2))

                fraction = match.group(3) or "0"

                if len(fraction) == 1:
                    fraction = fraction + "0"

                elif len(fraction) == 3:
                    fraction = fraction[:2]

                milliseconds = int(fraction)

                timestamp = (
                    minutes * 60
                    + seconds
                    + milliseconds / 100
                )

                result.append({
                    "time": timestamp,
                    "text": text
                })

        result.sort(key=lambda item: item["time"])

        return result

    def extract_lyrics(self, data):

        plain = data.get("plainLyrics") or ""

        synced = self.parse_synced_lyrics(
            data.get("syncedLyrics")
        )

        return {
            "plain": plain.strip(),
            "synced": synced,
            "has_sync": bool(synced)
        }

    
    def get_lyrics(self, title, artist, album="", duration=0):

        empty_result = {
            "plain": "",
            "synced": [],
            "has_sync": False
        }

        params = {
            "track_name": title,
            "artist_name": artist
        }

        if album:
            params["album_name"] = album

        if duration and 1 <= duration <= 3600:
            params["duration"] = int(duration)

        try:

            response = self.session.get(
                f"{self.BASE_URL}/get",
                params=params,
                timeout=15
            )

            if response.status_code == 200:

                result = self.extract_lyrics(
                    response.json()
                )

                if result["has_sync"]:
                    print(f"Letras sincronizadas encontradas: {title}")
                elif result["plain"]:
                    print(f"Solo letras sin sincronización: {title}")

                return result

            elif response.status_code != 404:

                response.raise_for_status()

        except requests.Timeout:

            print("Timeout buscando letras exactas.")

        except requests.RequestException as error:

            print(f"Error buscando letra exacta: {error}")

        except (ValueError, TypeError) as error:

            print(f"Error procesando respuesta LRCLIB: {error}")

        # Búsqueda alternativa
        try:

            result = self.search_lyrics(title, artist)

            if result and (
                result["plain"] or result["synced"]
            ):

                if result["has_sync"]:
                    print(f"Letras sincronizadas encontradas: {title}")
                else:
                    print(f"Letra encontrada sin sincronización: {title}")

                return result

        except Exception as error:

            print(f"Error en búsqueda alternativa: {error}")

        print(f"No se encontraron letras: {title}")

        return empty_result


    def search_lyrics(self, title, artist):

        try:

            response = self.session.get(
                f"{self.BASE_URL}/search",
                params={
                    "q": f"{title} {artist}"
                },
                timeout=15
            )

            response.raise_for_status()

            results = response.json()

            target_title = self.normalize(title)
            target_artist = self.normalize(artist)

            for result in results:

                result_title = self.normalize(
                    result.get("trackName", "")
                )

                result_artist = self.normalize(
                    result.get("artistName", "")
                )

                if (
                    result_title == target_title
                    and result_artist == target_artist
                ):

                    return self.extract_lyrics(result)

            return {
                "plain": "",
                "synced": [],
                "has_sync": False
            }

        except requests.RequestException as error:

            print(f"Error buscando letras: {error}")

            return {
                "plain": "",
                "synced": [],
                "has_sync": False
            }
