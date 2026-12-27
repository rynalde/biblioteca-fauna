#!/bin/bash
# Gera os bichos pedidos (todos, se nenhum for dito) em saida/<bicho>/, dois por vez.
# uso: ./gerar.sh [bicho ...]      BLENDER=/caminho/do/blender  VEZES=2  SAIDA=/outra/pasta
cd "$(dirname "$0")" || exit 1
export BLENDER=${BLENDER:-blender} SAIDA=${SAIDA:-$PWD/saida}
command -v "$BLENDER" > /dev/null || { echo "Blender não encontrado. Defina BLENDER=/caminho/do/blender" >&2; exit 1; }
mkdir -p "$SAIDA"
um() {
  local log=$SAIDA/$1.log etapas=bichos/$1.py f
  [ "$1" = onca ] && etapas="onca/corpo.py onca/cabeca.py"
  : > "$log"; rm -f "$SAIDA/$1/$1.glb"
  for f in $etapas; do
    [ -f "$f" ] || { echo "$1: não existe $f" >&2; return 1; }
    "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$f" >> "$log" 2>&1 || { echo "ERRO em $1, veja $log" >&2; return 1; }
  done
  [ -f "$SAIDA/$1/$1.glb" ] || { echo "ERRO em $1: sem .glb, veja $log" >&2; return 1; }
  grep FINAL "$log" | tail -1
}
export -f um
[ $# -eq 0 ] && set -- onca $(basename -s .py bichos/*.py)
printf '%s\n' "$@" | xargs -P"${VEZES:-2}" -I{} bash -c 'um {}'
