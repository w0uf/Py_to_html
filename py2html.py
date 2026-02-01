#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pyhtml.py - Convertisseur de code Python vers HTML avec coloration syntaxique
Version 2.0.1

Convertit un fichier Python (.txt) en HTML formaté avec coloration syntaxique.
Utilise un tokenizer pour un parsing robuste et fiable.

Auteur: Laurent Petitprez (site2wouf.fr)
Licence: MIT
"""

import keyword
import html
import tokenize
import io
import argparse
from typing import List, Tuple, Optional

# =============================================================================
# CONFIGURATION DES THÈMES
# =============================================================================

THEMES = {
    'default': {
        'keyword': 'orange',
        'builtin': 'purple',
        'string': '#04B404',
        'comment': 'red',
        'number': '#0080FF',
        'operator': '#666',
        'background': 'transparent',
        'border': '3px ridge grey'
    },
    'dark': {
        'keyword': '#FF79C6',
        'builtin': '#BD93F9',
        'string': '#50FA7B',
        'comment': '#6272A4',
        'number': '#FFB86C',
        'operator': '#F8F8F2',
        'background': '#282A36',
        'border': '3px solid #44475A'
    },
    'github': {
        'keyword': '#D73A49',
        'builtin': '#6F42C1',
        'string': '#032F62',
        'comment': '#6A737D',
        'number': '#005CC5',
        'operator': '#D73A49',
        'background': '#F6F8FA',
        'border': '1px solid #E1E4E8'
    }
}


# =============================================================================
# CONFIGURATION HTML
# =============================================================================

def get_html_wrapper(theme: str = 'default', show_line_numbers: bool = False) -> Tuple[str, str]:
    """
    Génère les balises HTML d'ouverture et de fermeture.

    Args:
        theme: Nom du thème de couleurs
        show_line_numbers: Afficher les numéros de lignes

    Returns:
        Tuple (intro_html, fin_html)
    """
    theme_colors = THEMES.get(theme, THEMES['default'])

    intro = '<em><a style="margin-left:35px; color:grey;" href="http://site2wouf.fr/python_vers_html.php">'
    intro += 'Code Python traduit en HTML:</a></em>'

    # Ajouter le CSS pour les numéros de lignes si nécessaire
    if show_line_numbers:
        intro += '''<style>
.code-with-lines {
    counter-reset: line;
}
.code-line {
    counter-increment: line;
    display: block;
}
.code-line::before {
    content: counter(line);
    display: inline-block;
    width: 3em;
    padding-right: 1em;
    margin-right: 0.5em;
    text-align: right;
    color: #999;
    border-right: 1px solid #ddd;
    user-select: none;
    -webkit-user-select: none;
    -moz-user-select: none;
    -ms-user-select: none;
}
</style>'''

    pre_class = ' class="code-with-lines"' if show_line_numbers else ''

    style = f"""margin-top:2px; 
margin-left:20px; 
font-size:120%;
border-radius: 20px;
max-width:800px; 
max-height:600px; 
padding-left:15px; 
overflow-x:auto;
border:{theme_colors['border']}; 
Line-Height: 1.5;
background:{theme_colors['background']};"""

    intro += f'<code><pre{pre_class} style="{style}">'
    fin = '</pre></code>'

    return intro, fin


def get_span_style(token_type: str, theme: str = 'default') -> str:
    """
    Retourne le style HTML pour un type de token donné.

    Args:
        token_type: Type de token (keyword, builtin, string, etc.)
        theme: Nom du thème de couleurs

    Returns:
        Balise <span> avec le style approprié
    """
    theme_colors = THEMES.get(theme, THEMES['default'])
    color = theme_colors.get(token_type, 'black')
    return f'<span style="color:{color}">'


# =============================================================================
# LISTES DES MOTS-CLÉS ET FONCTIONS NATIVES
# =============================================================================

KEYWORDS = set(keyword.kwlist)

BUILTINS = {
    'abs', 'all', 'any', 'ascii', 'bin', 'bool', 'bytes', 'callable', 'chr',
    'classmethod', 'compile', 'complex', 'delattr', 'dict', 'dir', 'divmod',
    'enumerate', 'eval', 'exec', 'filter', 'float', 'format', 'frozenset',
    'getattr', 'globals', 'hasattr', 'hash', 'help', 'hex', 'id', 'input',
    'int', 'isinstance', 'issubclass', 'iter', 'len', 'list', 'locals',
    'map', 'max', 'memoryview', 'min', 'next', 'object', 'oct', 'open',
    'ord', 'pow', 'print', 'property', 'range', 'repr', 'reversed', 'round',
    'set', 'setattr', 'slice', 'sorted', 'staticmethod', 'str', 'sum',
    'super', 'tuple', 'type', 'vars', 'zip', '__import__'
}


# =============================================================================
# TOKENIZER
# =============================================================================

def tokenize_python(code: str, theme: str = 'default', show_line_numbers: bool = False) -> str:
    """
    Convertit du code Python en HTML avec coloration syntaxique.
    Utilise le module tokenize de Python pour un parsing robuste.

    Args:
        code: Code Python source
        theme: Nom du thème de couleurs
        show_line_numbers: Afficher les numéros de lignes

    Returns:
        Code HTML formaté
    """
    result = []
    last_line = 0
    last_col = 0

    # Préparer le code pour tokenize
    readline = io.StringIO(code).readline

    try:
        tokens = tokenize.generate_tokens(readline)

        for tok in tokens:
            tok_type = tok.type
            tok_string = tok.string
            start_line, start_col = tok.start
            end_line, end_col = tok.end

            # Gérer les sauts de ligne et espaces entre tokens
            if start_line > last_line:
                # Nouvelle ligne
                if show_line_numbers and last_line > 0:
                    result.append('</span>')
                    # Ajouter des lignes vides si nécessaire
                    for _ in range(start_line - last_line - 1):
                        result.append('<span class="code-line"></span>')
                    result.append('<span class="code-line">')
                else:
                    result.append('\n' * (start_line - last_line))
                    if show_line_numbers and last_line == 0:
                        # Première ligne
                        result.append('<span class="code-line">')
                last_col = 0

            # Ajouter les espaces avant le token
            if start_col > last_col:
                result.append(' ' * (start_col - last_col))

            # Échapper le HTML
            escaped = html.escape(tok_string)

            # Ignorer les tokens NEWLINE et NL (ils sont gérés par les sauts de ligne)
            if tok_type in (tokenize.NEWLINE, tokenize.NL):
                last_line = end_line
                last_col = end_col
                continue

            # Appliquer la coloration selon le type de token
            if tok_type == tokenize.COMMENT:
                result.append(f'{get_span_style("comment", theme)}{escaped}</span>')

            elif tok_type == tokenize.STRING:
                result.append(f'{get_span_style("string", theme)}{escaped}</span>')

            elif tok_type == tokenize.NUMBER:
                result.append(f'{get_span_style("number", theme)}{escaped}</span>')

            elif tok_type == tokenize.NAME:
                if tok_string in KEYWORDS:
                    result.append(f'{get_span_style("keyword", theme)}{escaped}</span>')
                elif tok_string in BUILTINS:
                    result.append(f'{get_span_style("builtin", theme)}{escaped}</span>')
                else:
                    result.append(escaped)

            elif tok_type == tokenize.OP:
                result.append(f'{get_span_style("operator", theme)}{escaped}</span>')

            else:
                result.append(escaped)

            last_line = end_line
            last_col = end_col

    except tokenize.TokenError as e:
        # En cas d'erreur de tokenisation, retourner le code brut
        print(f"Erreur de tokenisation: {e}")
        return html.escape(code)

    if show_line_numbers:
        result.append('</span>')

    return ''.join(result)


# =============================================================================
# FONCTION PRINCIPALE
# =============================================================================

def convert_file(input_file: str = "py.txt",
                 output_file: str = "py.htm",
                 theme: str = 'default',
                 program_name: str = "",
                 source_link: str = "",
                 show_line_numbers: bool = False,
                 interactive: bool = True) -> None:
    """
    Convertit un fichier Python en HTML avec coloration syntaxique.

    Args:
        input_file: Fichier d'entrée contenant le code Python
        output_file: Fichier de sortie HTML
        theme: Thème de couleurs ('default', 'dark', 'github')
        program_name: Nom du programme (optionnel)
        source_link: Lien vers les sources (optionnel)
        show_line_numbers: Afficher les numéros de lignes
        interactive: Mode interactif (demander nom et lien)
    """
    try:
        # Lire le fichier source
        with open(input_file, 'r', encoding='utf-8') as f:
            code = f.read()
    except FileNotFoundError:
        print(f"❌ Erreur: Le fichier '{input_file}' n'existe pas.")
        return
    except UnicodeDecodeError:
        print(f"❌ Erreur: Le fichier '{input_file}' n'est pas encodé en UTF-8.")
        return

    # Mode interactif
    if interactive and not program_name:
        print("\n🎨 Choisissez un thème de couleurs :")
        print("  1. default (original)")
        print("  2. dark (fond sombre)")
        print("  3. github (style VSCode)")
        theme_choice = input("Thème [1/2/3] (défaut: 1) : ").strip()

        theme_map = {'1': 'default', '2': 'dark', '3': 'github', '': 'default'}
        if theme_choice in theme_map:
            theme = theme_map[theme_choice]

        line_choice = input("Afficher les numéros de lignes ? [o/N] : ").strip().lower()
        if line_choice in ['o', 'oui', 'y', 'yes']:
            show_line_numbers = True

        program_name = input("\n(Facultatif) Entrez le nom du programme : ").strip()
        if program_name:
            source_link = input("(Facultatif) Entrez un lien hypertexte : ").strip()

    # Générer le HTML
    intro, fin = get_html_wrapper(theme, show_line_numbers)
    html_code = tokenize_python(code, theme, show_line_numbers)

    # Construire le résultat final
    result = intro + html_code + fin

    # Ajouter les métadonnées si fournies
    if program_name and source_link:
        result += f'<p style="text-align:right; width:600px; margin-top:2px;"><em><a style="color:grey;" href="{source_link}">{program_name}</a></em></p>'
    elif program_name:
        result += f'<p style="text-align:right; width:600px; margin-top:2px; color:grey;"><em>{program_name}</em></p>'

    # Écrire le fichier de sortie
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(result)
        print(f"✅ Conversion réussie! Fichier créé: {output_file}")
    except IOError as e:
        print(f"❌ Erreur lors de l'écriture du fichier: {e}")


# =============================================================================
# CLI
# =============================================================================

def main():
    """Point d'entrée principal avec support CLI."""
    parser = argparse.ArgumentParser(
        description='Convertit du code Python en HTML avec coloration syntaxique',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  python pyhtml.py                          # Mode interactif (défaut)
  python pyhtml.py -i script.py -o out.html # Conversion simple
  python pyhtml.py -t dark -l               # Thème sombre avec numéros de lignes
  python pyhtml.py --no-interactive         # Sans questions interactives
        """
    )

    parser.add_argument('-i', '--input', default='py.txt',
                        help='Fichier Python source (défaut: py.txt)')
    parser.add_argument('-o', '--output', default='py.htm',
                        help='Fichier HTML de sortie (défaut: py.htm)')
    parser.add_argument('-t', '--theme', choices=['default', 'dark', 'github'],
                        default='default',
                        help='Thème de couleurs (défaut: default)')
    parser.add_argument('-n', '--name', default='',
                        help='Nom du programme')
    parser.add_argument('-s', '--source', default='',
                        help='Lien vers les sources')
    parser.add_argument('-l', '--line-numbers', action='store_true',
                        help='Afficher les numéros de lignes')
    parser.add_argument('--no-interactive', action='store_true',
                        help='Désactiver le mode interactif')
    parser.add_argument('-v', '--version', action='version',
                        version='%(prog)s 2.0.1')

    args = parser.parse_args()

    print("🐍 Convertisseur Python → HTML v2.0")
    print("=" * 50)

    convert_file(
        input_file=args.input,
        output_file=args.output,
        theme=args.theme,
        program_name=args.name,
        source_link=args.source,
        show_line_numbers=args.line_numbers,
        interactive=not args.no_interactive
    )


if __name__ == "__main__":
    main()