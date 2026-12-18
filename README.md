# Fuso UTM no Canvas

<p align="center">
  <img src="qgis_fuso_canvas/icon.png" alt="Ícone do plugin Fuso UTM no Canvas" width="112">
</p>

<p align="center">
  <strong>Identifique o fuso UTM da área visível no canvas do QGIS e compare-o com o CRS do projeto.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/QGIS-3.22%2B-589632?logo=qgis&logoColor=white" alt="QGIS 3.22 ou superior">
  <img src="https://img.shields.io/badge/versão-1.4.0-blue" alt="Versão 1.4.0">
  <img src="https://img.shields.io/badge/categoria-Decoração-1f6feb" alt="Categoria Decoração">
</p>

## Visão geral

**Fuso UTM no Canvas** é um complemento para QGIS que mantém visível a zona UTM e o hemisfério do centro da área de trabalho. A indicação é calculada a partir da extensão exibida no canvas, independentemente do CRS escolhido para o projeto.

O plugin também pode mostrar o CRS do projeto e indicar visualmente se ele corresponde ao fuso da área exibida.

## Funcionalidades

- Exibição permanente da zona UTM e do hemisfério no canvas.
- Cálculo do fuso a partir do centro da extensão visível, transformado para coordenadas geográficas.
- Comparação entre o fuso da área visível e o fuso UTM do CRS do projeto.
- Semáforo visual ativado por padrão:
  - verde: zona e hemisfério coincidem;
  - vermelho: zona ou hemisfério são diferentes.
- Opção para desativar o semáforo.
- Exibição opcional do nome e do código EPSG do CRS do projeto.
- Escolha da posição da etiqueta em qualquer um dos quatro cantos do canvas.
- Configuração do tamanho da fonte, cores e transparência do fundo.
- Preferências salvas nas configurações do QGIS.

## Como o fuso é calculado

O plugin transforma o centro da extensão visível para longitude e latitude e calcula a zona UTM correspondente. Assim, a indicação representa a região mostrada no canvas, não necessariamente o CRS do projeto.

O semáforo só consegue comparar os fusos quando o CRS do projeto é UTM e sua zona e hemisfério podem ser identificados. Para outros tipos de CRS, a etiqueta usa a cor neutra configurada.

> Se a área visível cruzar o limite entre zonas UTM, a zona indicada será a do centro da extensão e pode não representar todas as feições exibidas.

## Instalação

### Pelo arquivo ZIP

1. Baixe o arquivo [**qgis_fuso_canvas.zip**](qgis_fuso_canvas.zip) na página do projeto ou na página de releases.
2. No QGIS, abra **Complementos > Gerenciar e Instalar Complementos...**.
3. Selecione **Instalar a partir do ZIP**.
4. Escolha o arquivo ZIP e conclua a instalação.
5. Ative **Fuso UTM no Canvas**, caso o QGIS não o ative automaticamente.

### Manualmente

1. Copie a pasta **qgis_fuso_canvas** para a pasta `python/plugins` do perfil ativo do QGIS. No perfil padrão do Windows, o caminho costuma ser:

   ```text
   %APPDATA%\QGIS\QGIS3\profiles\default\python\plugins
   ```

2. Reinicie o QGIS.
3. Ative o plugin em **Complementos > Gerenciar e Instalar Complementos...**.

## Como usar

1. Ative o plugin **Fuso UTM no Canvas** na barra de ferramentas ou no menu **Complementos**.
2. A etiqueta exibirá o fuso UTM do centro da área visível.
3. Para ajustar a posição ou a aparência, abra **Complementos > Fuso UTM no Canvas > Configurações...**.

## Configurações

### Geral

- Mostrar ou ocultar a etiqueta no canvas.
- Mostrar ou ocultar o CRS do projeto na segunda linha.
- Ativar ou desativar o semáforo de fusos.
- Posicionar a etiqueta no canto superior esquerdo, superior direito, inferior esquerdo ou inferior direito.

### Aparência

- Ajustar a fonte entre 8 e 32 pt.
- Escolher a cor do texto.
- Definir uma cor neutra para o fundo.
- Personalizar as cores para mesmo fuso e fuso diferente.
- Ativar ou desativar a transparência e definir seu percentual.

Por padrão, o semáforo fica ativado. A transparência também fica ativada, inicialmente em 20%.

## Requisitos

- QGIS 3.22 ou superior.
- Um CRS de projeto válido para calcular o fuso da área visível.

## Estrutura do projeto

```text
.
├── qgis_fuso_canvas/
│   ├── __init__.py
│   ├── fuso_canvas.py
│   ├── icon.png
│   ├── metadata.txt
│   └── README.md
├── qgis_fuso_canvas.zip
└── README.md
```
