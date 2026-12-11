# llama.cpp como servidor de IA

Alternativa ligera a Ollama. Usa directamente un archivo de modelo `.gguf`.

1. Descarga llama.cpp para tu sistema desde su página oficial de versiones en GitHub (`ggml-org/llama.cpp`).
2. Descarga un modelo `.gguf` pequeño. Por ejemplo, un Llama 3.2 3B Instruct en `Q4_K_M` (unos 2 GB).
3. Arranca el servidor para que escuche en la red local:

   ```
   llama-server -m modelo.gguf --host 0.0.0.0 --port 8080 -c 4096
   ```

4. En la app: **Proveedor → "llama.cpp server en la red local"**.
   - URL: `http://IP-DE-LA-PC:8080/v1/chat/completions`
   - Modelo: `local` (llama.cpp ignora el nombre)
   - Clave: vacía, salvo que arranques el servidor con `--api-key`.

Abre el puerto 8080 en el firewall de la PC, igual que en `instalar-ollama-windows.ps1`.
