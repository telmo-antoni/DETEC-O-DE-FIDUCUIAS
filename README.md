# Detecção de Fiduciais e Alinhamento de PCBs

Ferramenta em Python para correção do desalinhamento angular de placas de circuito impresso utilizando OpenCV e Matplotlib.

## Funcionalidades

- Seleção manual de dois fiduciais em uma imagem de referência e na imagem analisada.
- Cálculo da diferença angular.
- Correção da rotação por transformação afim.
- Visualização dos fiduciais e da imagem corrigida.
- Exportação da imagem corrigida e das coordenadas em CSV.

## Instalação

```bash
pip install -r requirements.txt
python Deteccao_Fiduciais.py
```

É necessário Python com Tkinter e ambiente gráfico. Em ambas as imagens, selecione os mesmos fiduciais físicos, na mesma ordem: inferior esquerdo e superior direito na referência. Para arquivos WebP, utilize uma versão PNG ou JPEG, pois o filtro de seleção original não inclui WebP.

## Limitações da versão inicial (V1.0)

A seleção é manual, não automática. As dimensões configuradas são 260 × 95 mm. A conversão de pixels para milímetros é aproximada e não representa coordenadas físicas calibradas quando há rotação, margens ou perspectiva. O código não corrige perspectiva nem realiza calibração óptica.

## Download

**[Baixar código-fonte completo (ZIP)](https://github.com/telmo-antoni/DETEC-O-DE-FIDUCUIAS/archive/refs/heads/main.zip)**

Este projeto é uma aplicação de visão computacional; não possui circuito elétrico próprio. Utilize imagens de PCBs que você esteja autorizado a compartilhar.
