# Clash Royale Wrapped

Página: https://federico5912.github.io/Clash-royale-wrapped/

Pide la Player Tag y obtiene los datos de una de estas formas:

1. **Token en la página.** Prueba `api.clashroyale.com` y luego `proxy.royaleapi.dev`.
   Para el proxy, el token se crea en https://developer.clashroyale.com con la IP `45.79.218.79`.
2. **Servidor local (sin token en la página).** Deja el campo Token vacío.
3. **Pegar JSON** de `/players/{tag}` y `/battlelog`.

El token no se guarda. Las cuentas vistas se guardan solo en el navegador (localStorage), sin el token.

## Servidor local

Requiere Python 3. En PowerShell, el token se escribe oculto y queda solo en esa ventana:

```powershell
$s = Read-Host 'Token' -AsSecureString; $env:CR_TOKEN = [Net.NetworkCredential]::new('', $s).Password
py -3 servidor.py
```

Luego abre http://127.0.0.1:8787/ (o la página de GitHub Pages en esa misma PC).
El token debe estar autorizado para tu IP pública, o para `45.79.218.79` si usas el proxy.
