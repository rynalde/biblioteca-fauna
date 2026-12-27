-- Como cada bicho se move, em studs por segundo. `ave`, `voa`: altura do voo. `escala`: exagero sobre o tamanho real.
return {
	onca = { anda = 5, corre = 26, medo = 38, bravo = 36, revida = 20, escala = 1.05 },
	cutia = { anda = 4, corre = 22, medo = 30, escala = 1.5 }, quati = { anda = 4, corre = 17, medo = 24, escala = 1.35 },
	guariba = { anda = 3.5, corre = 14, medo = 24, escala = 1.25 }, anta = { anda = 4, corre = 19, medo = 26, escala = 1.05 },
	arara = { ave = true, anda = 1.6, corre = 21, medo = 30, voa = 24, escala = 1.5 }, tamandua = { anda = 3.4, corre = 13, medo = 18, revida = 15, escala = 1.1 },
	lobo_guara = { anda = 6, corre = 23, medo = 34, escala = 1.1 }, ema = { ave = true, anda = 4.5, corre = 25, medo = 32, escala = 1 },
	tatu = { anda = 3, corre = 15, medo = 16, escala = 1.5 }, bode = { anda = 4, corre = 18, medo = 18, escala = 1.1 },
	carcara = { ave = true, anda = 2, corre = 20, medo = 28, voa = 30, escala = 1.5 }, capivara = { anda = 3.4, corre = 17, medo = 22, margem = 40, escala = 1.15 },
	guara = { ave = true, anda = 2.4, corre = 18, medo = 30, voa = 20, margem = 16, agua = true, escala = 1.4 },
	jacare = { anda = 2, corre = 17, medo = 0, margem = 5, agua = true, morde = 18, revida = 18, escala = 1.05 },
}
