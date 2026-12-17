/* The engine's hot arithmetic (mozaik/bio/hizli.py says why, KARARLAR #127).
 *
 * Every operation is written in the order NumPy performs it in the expressions
 * these replace, because a different association rounds differently and the
 * whole point is that the two paths agree bit for bit. `tests/test_hizli.py`
 * checks that they do, on random state and on a real brain, and the engine's
 * fingerprint test guards the default path.
 *
 * Compiled with -ffp-contract=off so the compiler cannot fuse a multiply and
 * an add into one instruction that rounds once instead of twice, and without
 * -ffast-math so it cannot reassociate anything.
 */

/* The whole per-neuron part of one step, in a single pass.
 *
 * Same arithmetic as the engine's NumPy branch, in the same order, so the
 * numbers are identical to the last bit. The only thing left in NumPy is
 * exp(-0.062 * v), passed in as `ex`: C's own exp need not round the way
 * NumPy's does, and the whole table depends on that rounding (KARARLAR #90).
 *
 * g is the (4, n) conductance block, row by row. `decay` holds five numbers:
 * the four synaptic decay factors and, last, the spike trace's.
 * `ext` is read and then cleared, as the engine does at the end of the step.
 */
void adim(double *v, double *u, double *g, const double *ex,
          const double *bias, double *ext, const double *noise,
          const double *nb, const unsigned char *lesion, double *refr,
          double *trace, double *rate,
          const double *a, const double *b, const double *c, const double *d,
          const double *decay, unsigned char *s,
          double dt, double refractory, long n)
{
    const double h = 0.5 * dt;
    const double hz = 1000.0 / dt;      /* spikes/ms -> Hz, as NumPy computes it */
    const double tau = dt / 50.0;
    const double E_EXC = 0.0, E_INH = -80.0;
    const double *g0 = g, *g1 = g + n, *g2 = g + 2 * n, *g3 = g + 3 * n;
    long i;

    for (i = 0; i < n; i++) {
        double I = (bias[i] + ext[i]) + noise[i] * nb[i];
        const double mg = 1.0 / (1.0 + ex[i] * (1.0 / 3.57));
        const double gE = g0[i] + g1[i] * mg;
        const double gI = g2[i] + g3[i];
        double Isyn = gE * E_EXC + gI * E_INH;
        double G = gE + gI;

        if (lesion[i] || refr[i] > 0.0) {   /* lesioned, or absolute refractory */
            I = -50.0;
            Isyn = 0.0;
            G = 0.0;
        }

        double vi = v[i];
        const double ui0 = u[i];
        int k;
        for (k = 0; k < 2; k++) {
            vi = (vi + h * (0.04 * vi * vi + 5.0 * vi + 140.0 - ui0 + I + Isyn))
                 / (1.0 + h * G);
            if (vi > 35.0) vi = 35.0;
        }
        double ui = ui0 + dt * a[i] * (b[i] * vi - ui0);

        const int fired = vi >= 30.0;
        s[i] = (unsigned char) fired;
        if (fired) {
            v[i] = c[i];
            u[i] = ui + d[i];
        } else {
            v[i] = vi;
            u[i] = ui;
        }

        refr[i] = fired ? refractory : refr[i] - dt;
        trace[i] = fired ? trace[i] * decay[4] + 1.0 : trace[i] * decay[4];
        rate[i] += ((fired ? 1.0 : 0.0) * hz - rate[i]) * tau;
        ext[i] = 0.0;
    }

    for (i = 0; i < 4; i++) {
        double *row = g + i * n;
        const double f = decay[i];
        long j;
        for (j = 0; j < n; j++)
            row[j] *= f;
    }
}

/* The weight update of one consolidation, in a single pass.
 *
 * Same arithmetic in the same order as the NumPy branch in Network._consolidate,
 * which is what it mirrors. NumPy reaches it through about a dozen gathers over
 * the plastic synapses and as many temporary arrays; here it is one walk with
 * no temporaries, and the eligible ones are found on the way instead of by a
 * separate search (KARARLAR #117 for why the others can be skipped at all).
 *
 * Every plastic synapse has its own entry in `pl`, so a weight is read and
 * written at most once and the order of the writes cannot matter; the test
 * checks that.
 *
 * Returns how many synapses were written into `taze`: the ones that are pulled
 * back toward their starting weight and have just started moving, which the
 * caller adds to its relax list. `elig` is left alone, because the caller still
 * has to see which entries were zero before it decays them.
 */
long pekistir(const long *pl, const double *lr, const unsigned char *hebb,
              const long *modi, const double *sig, const double *elig,
              const double *wmax, const unsigned char *soft,
              const double *relax, const double *w0,
              const unsigned char *rx_flag, unsigned char *rx_in,
              long *taze, double *sw, double every, long m)
{
    long i, nt = 0;
    for (i = 0; i < m; i++) {
        const double e = elig[i];
        if (e == 0.0)
            continue;
        const double mod = hebb[i] ? 1.0 : sig[modi[i]];
        const double wm = wmax[i];
        double w = sw[pl[i]];
        double dw = lr[i] * mod * e * every;
        if (soft[i])
            dw = dw * (dw > 0.0 ? (wm - w) / wm : w / wm);
        w = w + dw + relax[i] * (w0[i] - w);
        if (w < 0.0) w = 0.0;          /* np.clip(w, 0.0, wmax) */
        if (w > wm) w = wm;
        sw[pl[i]] = w;
        if (rx_flag[i] && !rx_in[i]) {
            rx_in[i] = 1;
            taze[nt++] = i;
        }
    }
    return nt;
}
