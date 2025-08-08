INSTRUÇÕES PARA GERAR O EXECUTÁVEL (Windows)

1) Baixe este pacote e extraia os arquivos.
2) Instale Python 3.8+ (se ainda não tiver) e garanta que 'python' e 'pip' estejam no PATH.
3) Abra o Prompt no diretório do projeto.
4) Execute: build_exe.bat
   - O script instala dependências (requirements.txt) e PyInstaller.
   - Em seguida gera um executável em dist\DashboardEmpresas.exe
5) Se preferir, rode apenas a aplicação sem gerar .exe:
   - pip install -r requirements.txt
   - streamlit run app.py

OBS: O PyInstaller pode gerar avisos; verifique a pasta 'dist' após o processo.
