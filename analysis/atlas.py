"""Generate the eight English audit plates, chart tables and vector atlas.

Run with the pinned environment from the repository root after the numerical
analysis. The waveform log is required to render H. All plotted quantities concern aggregates or labeled scenarios.
"""
import csv
import gc
import html
import os
from decimal import Decimal as D
from pathlib import Path
import math
import re

os.environ['SOURCE_DATE_EPOCH'] = '0'
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np
from scipy import stats

OUT = Path('plates')
OUT.mkdir(exist_ok=True)
NAVY, TEXT, MUTED = '#102E44', '#23475A', '#496271'
TEAL, RED, BLUE = '#006B66', '#A33C19', '#255E88'
RULE, WASH, MINT, PEACH = '#CDDCDF', '#F1F5F7', '#E0F2EF', '#FFF0E5'
FONT = 'DejaVu Sans'
plt.rcParams.update({
    'text.color': NAVY, 'font.family': FONT, 'font.size': 10,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.spines.bottom': False, 'axes.spines.left': False,
    'axes.labelcolor': TEXT, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'figure.facecolor': 'white', 'figure.dpi': 100, 'savefig.facecolor': 'white',
    'pdf.fonttype': 42, 'svg.fonttype': 'path', 'svg.hashsalt': 'erp-atlas-1',
    'text.parse_math': False,
})
PDF_METADATA = {'Creator': 'Matplotlib', 'Producer': 'Matplotlib',
                'CreationDate': None, 'ModDate': None, 'Author': None}
DOI = 'Badarni-Zahalka et al. (2025)    /    doi.org/10.1038/s41598-025-24476-9'


def read(path):
    with open(path, encoding='utf-8') as src:
        return list(csv.DictReader(src))


def index(path, field='id'):
    rows = read(path)
    by_id = {r[field]: r for r in rows}
    assert len(by_id) == len(rows)
    return by_id


def formatted(x):
    return f'{x:+.2f}'.replace('-', '−')


def line(fig, x1, y1, x2, y2, color=RULE, width=.75):
    fig.add_artist(Line2D([x1, x2], [y1, y2], transform=fig.transFigure,
                          lw=width, color=color, solid_capstyle='butt'))


def fill(fig, x, y, w, h, color, z=-2):
    fig.add_artist(Rectangle((x, y), w, h, transform=fig.transFigure,
                             color=color, ec='none', zorder=z))


def label(fig, x, y, text, size=10.5, color=NAVY, bold=False, align='left', **kw):
    return fig.text(x, y, text, fontsize=size, color=color, va='center',
                    weight='bold' if bold else 'normal', ha=align, **kw)


def page(letter, topic, title, sub, notes, locator):
    fig = plt.figure(figsize=(11, 7.2))
    label(fig, .047, .949, 'P3    /    EVIDENCE REVIEW', 9.5, TEAL, True)
    label(fig, .953, .949, topic.upper() + '    /    ' + letter, 9.5, TEAL, True, 'right')
    line(fig, .047, .919, .953, .919, NAVY, 1.1)
    label(fig, .045, .862, title, 20.3, NAVY, True)
    label(fig, .047, .799, sub, 11.4, TEXT)
    line(fig, .047, .165, .953, .165, NAVY)
    for i, text in enumerate(notes):
        label(fig, .047, .131-.037*i, text, 9.9, TEXT)
    label(fig, .047, .039, DOI, 8.7, MUTED)
    label(fig, .953, .039, locator, 8.7, MUTED, True, 'right')
    return fig


def plot(fig, box, limits, ticks, ylimits=(0, 1), zero=True):
    ax = fig.add_axes(box, facecolor='none')
    ax.set(xlim=limits, ylim=ylimits, xticks=ticks, yticks=[])
    ax.tick_params(axis='x', length=0, pad=7, labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color=RULE, lw=.75)
    if zero:
        ax.axvline(0, color=TEXT, lw=1.1, zorder=1)
    return ax


def band(ax, y, low, high, estimate, color, marker='o', open_mark=False):
    ax.plot([low, high], [y, y], lw=1.7, color=color, marker='|',
            ms=9, mew=1.5, solid_capstyle='butt')
    ax.plot([estimate], [y], ls='', color=color, marker=marker,
            mfc='white' if open_mark else color, mew=1.55, ms=6.7)


def finish(pdf, fig, name, rows):
    # Check the page bounds in addition to visual review of the rendered PDF.
    fig.canvas.draw()
    for text in fig.texts:
        extent = text.get_window_extent().transformed(fig.transFigure.inverted())
        assert extent.xmin > .013 and extent.xmax < .987, (name, text.get_text(), extent)
    assert rows and all(row.keys() == rows[0].keys() for row in rows)
    with (OUT/(name+'.csv')).open('w', encoding='utf-8', newline='') as out:
        wr = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
    pdf.savefig(fig)
    title, sub = fig.texts[2].get_text(), fig.texts[3].get_text()
    alt = ' '.join([sub, fig.texts[4].get_text(), fig.texts[5].get_text()])
    fig.savefig(OUT/(name+'.pdf'), metadata={**PDF_METADATA, 'Title': title, 'Subject': alt})
    fig.savefig(OUT/(name+'.svg'), metadata={'Date': None, 'Creator': 'Matplotlib'})
    # Alternative text accompanies outlined vector glyphs. Strip trailing
    # spaces emitted by the path backend while keeping line separators.
    path = OUT/(name+'.svg')
    svg = path.read_text(encoding='utf-8')
    svg = svg.replace(' <metadata>', f' <title>{html.escape(title)}</title>\n <desc>{html.escape(alt)}</desc>\n <metadata>', 1)
    path.write_text(''.join(s.rstrip()+'\n' for s in svg.splitlines()), encoding='utf-8')
    fig.savefig(OUT/(name+'.png'), dpi=600, metadata={'Software': 'Matplotlib'})
    plt.close(fig)
    gc.collect()


ERP = {(r['id'], r['group']): r for r in read('data/erp.csv')}
MEANS = index('results/means.csv')
EXTRA = {k: v['value'] for k, v in index('data/extra.csv').items()}
STIMULI = list(zip('NTS', ['Novel', 'Target', 'Standard']))


def latency(pdf):
    fig = page('A', 'Latency', 'The Pz target latency gap changes sign across sources',
               'Peak latency in milliseconds. Positive values indicate later peaks in children with cochlear implants (CI).',
               ['Whiskers show separate 95% Welch intervals at nominal counts of 25 CI and 28 normal-hearing (NH) children.',
                'The sources describe one study. Its Mann–Whitney tests compare ranks. These added intervals compare means.'],
               'Results, p. 5   /   Table 3, p. 7')
    cols = [.047, .185, .262, .676, .759, .952]
    for i, (txt, ha) in enumerate(zip(['Stimulus', 'Source', 'Earlier in CI', 'Later in CI', 'CI − NH', '95% interval'],
                                      ['left', 'left', 'left', 'right', 'right', 'right'])):
        label(fig, cols[i], .723, txt, 9.6, MUTED, True, ha)
    line(fig, .047, .696, .953, .696)
    fill(fig, .047, .404, .906, .146, WASH)
    ax = plot(fig, [.262, .258, .414, .438], (-96, 96), [-80, -40, 0, 40, 80], (0, 6))
    rows = []
    for i, (stim, caption) in enumerate(STIMULI):
        label(fig, .055, .696-.073*(2*i+1), caption, 11.1, NAVY, True)
        for j, (source, stub, color, shape) in enumerate([('Text', 'PText', RED, 's'),
                                                         ('Table 3', 'P', TEAL, 'o')]):
            m = MEANS[stub+stim+'.lat']
            center, low, high = map(float, [m['CI_minus_NH'], m['Welch95L'], m['Welch95U']])
            a, b = (ERP['P'+stim, g] for g in ('CI', 'NH'))
            mn, sd = ('prose_ms', 'prose_sd') if j == 0 else ('lat_ms', 'sd_ms')
            assert (a['n'], b['n']) == ('25', '28')
            assert abs(float(a[mn])-float(b[mn])-center) < 1e-8
            assert -96 < low < center < high < 96
            y = .696-.073*(2*i+j+.5)
            label(fig, .185, y, source, 10.7, color, True)
            band(ax, 5.5-2*i-j, low, high, center, color, shape, j == 0)
            label(fig, .759, y, formatted(center), 11, color, True, 'right')
            label(fig, .952, y, f'[{formatted(low)},  {formatted(high)}]', 10.6, TEXT, False, 'right')
            rows.append(dict(stimulus=caption, source=source,
                             CI_n=a['n'], NH_n=b['n'], CI_mean_ms=a[mn], NH_mean_ms=b[mn],
                             CI_sd_ms=a[sd], NH_sd_ms=b[sd], CI_minus_NH_ms=center,
                             Welch95_low_ms=low, Welch95_high_ms=high))
    finish(pdf, fig, 'A_latency', rows)


def transposition(pdf):
    fig = page('B', 'Source comparison', 'All 12 Pz text values recur in the opposite FCz group',
               'Peak latency in milliseconds. The central columns compare two passages on page 5 at printed precision.',
               ['CI denotes the cochlear implant group (25 children) and NH the normal-hearing group (28), using nominal counts.',
                'The repeated values concern means and SDs only. The group assignments in the Pz text need confirmation.'],
               'Results, p. 5   /   Table 3, p. 7')
    for x, txt in [(.05, 'Pz stimulus'), (.355, 'Pz text'), (.604, 'FCz text, other group'),
                   (.838, 'Pz Table 3')]:
        label(fig, x, .722, txt, 11, NAVY, True, 'left' if x < .1 else 'center')
    cols = [[.257, .37, .453], [.499, .612, .695], [.742, .855, .938]]
    fill(fig, .232, .234, .485, .452, MINT)
    fill(fig, .722, .234, .231, .452, WASH)
    for group in cols:
        for i, name in enumerate(('Group', 'Mean', 'SD')):
            label(fig, group[i], .658, name, 9.7, MUTED, True, 'left' if i == 0 else 'right')
    line(fig, .047, .631, .953, .631)
    line(fig, .473, .246, .473, .674, '#9DC6C2')
    rows = []
    for i, (code, stimulus) in enumerate(STIMULI):
        label(fig, .055, .565-.132*i, stimulus, 11.3, NAVY, True)
        if i:
            line(fig, .047, .631-.132*i, .953, .631-.132*i, '#BDD2D2')
        for j, (g, other) in enumerate([('CI', 'NH'), ('NH', 'CI')]):
            y = .598-.066*(2*i+j)
            a, b = ERP['P'+code, g], ERP['F'+code, other]
            fields = [(g, a['prose_ms'], a['prose_sd']),
                      (other, b['prose_ms'], b['prose_sd']), (g, a['lat_ms'], a['sd_ms'])]
            assert fields[0][1:] == fields[1][1:]
            assert all(float(x) != float(z) for x, z in zip(fields[0][1:], fields[2][1:]))
            for k, triplet in enumerate(fields):
                for m, val in enumerate(triplet):
                    c = MUTED if m == 0 else TEAL if k < 2 else NAVY
                    label(fig, cols[k][m], y, val, 11, c, m != 0 and k < 2,
                          'left' if m == 0 else 'right')
            rows.append(dict(stimulus=stimulus, Pz_group=g, FCz_group=other,
                             Pz_text_mean_ms=a['prose_ms'], FCz_text_mean_ms=b['prose_ms'],
                             Pz_text_SD_ms=a['prose_sd'], FCz_text_SD_ms=b['prose_sd'],
                             Pz_table_mean_ms=a['lat_ms'], Pz_table_SD_ms=a['sd_ms']))
    finish(pdf, fig, 'B_transposition', rows)


def span(pdf):
    fig = page('C', 'Digit span', 'The two-task model cannot fit both reported effects',
               'Digit span group effect and group × task interaction. All checks assume 25 CI and 28 NH complete cases.',
               ['Upper bars allow nearest rounding. Lower bars allow truncation. Dots mark the printed F values.',
                'The pooled two-task model assumes the same children and scores throughout. Overlap alone cannot prove a fit.'],
               'Table 1, p. 3   /   F with 1 and 51 df')
    enc = {(x['quantity'], x['rule']): x for x in read('results/enclosures.csv')}
    tests = index('data/tests.csv')
    rows = []
    fill(fig, .047, .493, .906, .188, WASH)
    ax = plot(fig, [.312, .222, .372, .459], (-.5, 25.5), [0, 5, 10, 15, 20, 25], (0, 5), False)
    for x, txt, ha in [(.05, 'Tested effect', 'left'), (.28, 'Printed F', 'right'),
                       (.498, 'F statistic', 'center'), (.828, 'Calculated bounds', 'center')]:
        label(fig, x, .737, txt, 10, MUTED, True, ha)
    for x, txt, c in [(.76, 'Nearest', TEAL), (.894, 'Truncation', BLUE)]:
        label(fig, x, .698, txt, 9.4, c, True, 'center')
    for i, (test, title, quantity, subtitle) in enumerate([
            ('group', 'Group', 'digit_group', 'Given interaction F = 10.66'),
            ('interaction', 'Interaction', 'digit_interaction_if_group_true', 'Given group F = 23.88'),
            ('forward', 'Forward', 'digit_forward', ''),
            ('task', 'Task', 'digit_task', 'Given interaction F = 10.66'),
            ('backward', 'Backward', 'digit_backward', '')]):
        y = .681-.459*(i+.5)/5
        label(fig, .054, y+(.014 if subtitle else 0), title, 11, NAVY, True)
        if subtitle:
            label(fig, .054, y-.02, subtitle, 8.4, MUTED)
        reported = tests[test]['F']
        col = RED if i < 2 else TEXT
        label(fig, .28, y, reported, 11.6, col, True, 'right')
        for j, (rule, color, xpos) in enumerate([('nearest', TEAL, .76), ('truncate', BLUE, .894)]):
            r = enc[quantity, rule]
            lo, hi = D(r['lower']), D(r['upper'])
            assert reported == r['compared_with'] and (r['status'] == 'excluded') == (i < 2)
            level = 4.5-i+(.14 if j == 0 else -.14)
            ax.plot([float(lo), float(hi)], [level, level], lw=4.3, color=color,
                    solid_capstyle='butt', zorder=3)
            # Outward rounding avoids implying a tighter enclosure.
            text = f'{math.floor(100*lo)/100:.2f}–{math.ceil(100*hi)/100:.2f}'
            label(fig, xpos, y, text, 9.8, color, False, 'center')
            rows.append(r)
        ax.plot(float(reported), 4.5-i, 'o', ms=5.8, mfc=col, mec='white', mew=.6, zorder=4)
    finish(pdf, fig, 'C_span', rows)


def interpolation(pdf):
    lo, hi, mean, sd = [float(EXTRA['interpolation.'+q]) for q in ('low', 'high', 'mean', 'sd')]
    assert (lo, hi, mean, sd) == (0, 3, 13, .89)
    n = int(EXTRA['cohort.included'])
    hypothetical = [10, 22, 16, 5]
    assert sum(hypothetical) == n == 53
    x = sum(i*k for i, k in enumerate(hypothetical))/n
    s = math.sqrt(sum(k*(i-x)**2 for i, k in enumerate(hypothetical))/(n-1))
    total_sd = math.sqrt((hi*mean-mean**2/n)/(n-1))
    assert round(s, 2) == sd and round(x, 1) == 1.3 and total_sd < sd-.005
    rows = [dict(low=lo, high=hi, printed_mean=mean, printed_SD=sd, cohort_n=n,
                 SD_bound_if_13_is_total=total_sd, hypothetical_mean=x, hypothetical_SD=s,
                 hypothetical_n0=hypothetical[0], hypothetical_n1=hypothetical[1],
                 hypothetical_n2=hypothetical[2], hypothetical_n3=hypothetical[3])]
    fig = page('D', 'EEG preprocessing', 'The stated mean exceeds the maximum channel count',
               'Electrodes interpolated. This check assumes that the mean, SD and range all refer to the same count.',
               ['For nonnegative counts up to 3, each squared count is at most three times that count. This bounds the SD.',
                'Both alternatives are hypothetical. The original processing logs would establish the units and denominator.'],
               'Methods, p. 11   /   EEG processing')
    ax = plot(fig, [.076, .556, .87, .127], (-.35, 14.35), range(15), zero=False)
    ax.plot([lo, hi], [.43, .43], c=TEAL, lw=7, solid_capstyle='butt')
    ax.plot([lo, hi], [.43, .43], color=TEAL, marker='|', ms=16, mew=2, ls='')
    ax.plot([mean], [.43], marker='D', ms=10, color=RED)
    ax.annotate('', xy=(hi+.12, .43), xytext=(mean-.24, .43),
                arrowprops=dict(arrowstyle='<->', color=MUTED, lw=1.25))
    for pos, label_text, color in [(1.5, 'Reported range  0–3', TEAL),
                                   (8, '10 electrodes beyond the range', MUTED),
                                   (13, 'Mean  13', RED)]:
        ax.text(pos, 1.05, label_text, ha='center', va='center', color=color, fontsize=11, weight='bold')
    line(fig, .047, .463, .953, .463)
    label(fig, .047, .418, 'Can the reported SD of 0.89 help distinguish possible explanations?', 13, NAVY, True)
    for i, (title, result, note) in enumerate([
            ('If 13 were a total across 53 children', 'Sample SD at most  0.830', 'This cannot round to 0.89.'),
            ('If the mean rounded to 1.3', 'Example sample SD   0.890', 'Counts 0, 1, 2, 3 with frequencies 10, 22, 16, 5.')]):
        off = .05+.47*i
        label(fig, off, .343, title, 11, TEXT, True)
        label(fig, off, .282, result, 14.5, RED if i == 0 else TEAL, True)
        label(fig, off, .225, note, 10.1, MUTED)
    line(fig, .483, .206, .483, .363)
    finish(pdf, fig, 'D_interpolation', rows)


def covariance(pdf):
    # Independent axes for within-group correlations of the two raw peak scores.
    ticks = np.linspace(-1, 1, 81)
    u, v = np.meshgrid(ticks, ticks)
    contributions = []
    for g, rho in [('CI', u), ('NH', v)]:
        a, b = (float(ERP[c, g]['sd_uV']) for c in ('FN', 'PT'))
        contributions.append((a*a+b*b-2*rho*a*b)/int(ERP['FN', g]['n']))
    a, b = contributions
    delta = float(MEANS['FN.amp']['CI_minus_NH'])-float(MEANS['PT.amp']['CI_minus_NH'])
    se = np.sqrt(a+b)
    df = (a+b)**2/(a*a/24+b*b/27)
    p = 2*stats.t.sf(abs(delta)/se, df)
    assert abs(delta+2.293) < 1e-10 and p.max() < .4 and p.min() > 0
    for r in read('results/contrast.csv'):
        if r['second'] == 'PT.amp':
            i = round(40*(float(r['rho'])+1))
            assert abs(float(r['approx_p'])-p[i,i]) < 1e-10
    rows = [dict(rho_CI=f'{x:.3f}', rho_NH=f'{y:.3f}', gap_uV=f'{delta:.3f}',
                 SE_uV=f'{z:.12g}', Welch_df=f'{d:.12g}', Welch_p=f'{prob:.12g}')
            for x,y,z,d,prob in zip(u.flat, v.flat, se.flat, df.flat, p.flat)]
    fig = page('E', 'Covariance', 'The direct peak comparison depends on correlation',
               'Each group gap is CI minus NH. The contrast is the FCz novel gap minus the Pz target gap.',
               ['Welch calculations assume the Table 2 margins and complete measurements for 25 CI and 28 NH children.',
                'Each point represents a covariance scenario. The correlations are unknown. No multiplicity adjustment is applied.'],
               'Table 2, p. 4   /   Raw amplitudes')
    ax = fig.add_axes([.13, .266, .307, .47])
    levels = [0, .01, .05, .1, .2, .3, .4]
    palette = ['#113A4E', '#125F72', '#398A91', '#79B3AD', '#B4D6C8', '#E8F0DE']
    ax.contourf(u, v, p, levels=levels, colors=palette, antialiased=False)
    ax.contour(u, v, p, levels=[.05], colors='white', linewidths=2.7)
    ax.contour(u, v, p, levels=[.05], colors=NAVY, linewidths=1.2, linestyles='dashed')
    ax.set(xticks=[-1, -.5, 0, .5, 1], yticks=[-1, -.5, 0, .5, 1])
    ax.set_xlabel('Correlation in CI children', labelpad=7)
    ax.set_ylabel('Correlation in NH children', labelpad=6)
    ax.tick_params(pad=4, length=2.5)
    for idx, (x,y) in enumerate([(0,0), (.8,.8)]):
        ax.plot(x, y, marker='o', ms=13.7, ls='', mec='white', mew=1.1, mfc=NAVY)
        ax.text(x, y, str(idx+1), color='white', ha='center', va='center', size=9, weight='bold')
    label(fig, .498, .706, 'Estimated contrast', 11.5, TEXT, True)
    label(fig, .498, .642, f'{delta:.3f} µV'.replace('-', '−'), 20, NAVY, True)
    label(fig, .498, .555, 'Two-sided p value', 10.5, TEXT, True)
    x0, w = .502, .07
    for i, color in enumerate(palette):
        fill(fig, x0+i*w, .492, w, .039, color)
    for i, tick in enumerate(['0', '.01', '.05', '.10', '.20', '.30', '.40']):
        label(fig, x0+w*i, .463, tick, 9, MUTED, False, 'center')
    for j, (x, y) in enumerate([(0,0), (.8,.8)]):
        yy = .39-.063*j
        label(fig, .499, yy, str(j+1), 10, NAVY, True, bbox=dict(boxstyle='circle,pad=.2', fc=WASH, ec=RULE))
        label(fig, .528, yy, f'Both correlations = {x:g}', 10.8, TEXT)
        idx = round((x+1)*40)
        label(fig, .929, yy, f'p = {p[idx,idx]:.5f}', 11, NAVY, True, 'right')
    label(fig, .497, .244, 'The dashed contour marks p = .05.', 10.6, MUTED)
    finish(pdf, fig, 'E_covariance', rows)


def equivalence(pdf):
    rows = read('results/equivalence.csv')
    assert all(float(r['conservative_low']) > 4 for r in rows)
    assert float(rows[0]['margin_infimum']) > .36*float(ERP['PT','NH']['amp_uV'])
    fig = page('F', 'Equivalence', 'The target interval allows a reduction of about 4.1 µV',
               'Pz target amplitude. A symmetric equivalence margin must exceed both absolute 90% interval endpoints.',
               ['The Welch intervals use the same Table 2 means and SDs under three candidate allocations. CI minus NH = −1.857 µV.',
                'At the nominal counts, the required margin exceeds 36% of the NH mean. A defensible margin needs outside evidence.'],
               'Table 2, p. 4   /   Two one-sided tests at .05')
    for x, text, ha in [(.05, 'CI / NH', 'left'), (.414, 'Mean difference and 90% interval (µV)', 'center'),
                        (.849, 'Margin infimum (µV)', 'center')]:
        label(fig, x, .726, text, 10.2, MUTED, True, ha)
    line(fig, .047, .694, .953, .694)
    fill(fig, .047, .567, .906, .127, WASH)
    ax = plot(fig, [.194, .318, .497, .376], (-5, 1.15), range(-5, 2), (0, 3))
    delta = float(MEANS['PT.amp']['CI_minus_NH'])
    for i, r in enumerate(rows):
        y = .694-.376*(i+.5)/3
        g = 2.5-i
        lo, hi = float(r['lower90']), float(r['upper90'])
        assert abs(delta-(lo+hi)/2) < 1e-10 and abs(float(r['margin_infimum'])+lo) < 1e-10
        band(ax, g, lo, hi, delta, TEAL, 'o')
        for z in (lo, hi):
            ax.text(z, g+.21, f'{z:+.3f}'.replace('-', '−'), ha='center', fontsize=9.2,
                    va='center', color=TEXT, bbox=dict(ec='none', fc=WASH if i == 0 else 'white', pad=.4))
        label(fig, .056, y+.012, r['nCI']+' / '+r['nNH'], 12.3, NAVY, True)
        label(fig, .056, y-.026, 'Nominal' if i == 0 else 'Alternative', 9, MUTED)
        label(fig, .851, y, f"{float(r['margin_infimum']):.5f}", 14.2, TEAL, True, 'center')
    label(fig, .047, .209, 'All three margin infima exceed 4 µV even after allowing for display precision.', 11.3, NAVY, True)
    finish(pdf, fig, 'F_equivalence', rows)


def adjustment(pdf):
    r = index('data/correlations.csv')['r553']
    assert r['r'] == '.553' and r['n_scenario'] == '25'
    fig = page('G', 'Multiple testing', 'The adjusted p in the text falls below the raw p',
               'The Results identify the CI group. Figure 1b reports the same r = .553 without specifying the sample.',
               ['For the same test, a standard unweighted Benjamini–Hochberg adjustment cannot lower the raw p value.',
                'The shaded region lies below every admissible raw p. The adjustment method and family need confirmation.'],
               'Results, p. 5   /   Figure 1b, p. 3')
    ax = plot(fig, [.305, .448, .53, .235], (0, .018), [0, .004, .008, .012, .016], (0,3), False)
    raw = float(r['text_p'])
    width = .001
    ax.axvspan(0, raw-width/2, color=PEACH, ec='none', zorder=-3)
    ax.axvline(raw-width/2, color=RED, lw=1, ls=(0,(3,3)))
    rows = []
    items = [('Raw p in text', 'text_p', NAVY, 'o'),
             ('Adjusted p in text', 'text_FDR', RED, 'D'),
             ('Adjusted p in caption', 'caption_FDR', BLUE, 's')]
    for i, (text, field, c, shape) in enumerate(items):
        y = .683-.235*(i+.5)/3
        x = float(r[field])
        assert len(r[field]) == 4
        lo, hi = x-width/2, x+width
        if i == 1:
            assert hi < raw-width/2
        label(fig, .047, y, text, 11.5, c, True)
        band(ax, 2.5-i, lo, hi, x, c, shape)
        label(fig, .939, y, r[field], 12.6, c, True, 'right')
        rows.append(dict(label=text, r=r['r'], p=r[field], low=f'{lo:.4f}', high=f'{hi:.4f}',
                         unrounded_r='', assumed_n='', example_raw='', example_adjusted=''))
    label(fig, .305, .726, 'Display uncertainty from rounding or truncation', 10.4, MUTED, True)
    label(fig, .939, .726, 'Printed', 10.4, MUTED, True, 'right')
    line(fig, .047, .368, .953, .368)
    label(fig, .047, .321, 'Can the caption and raw p value agree?', 13.2, NAVY, True)
    example_r, n = .5534, int(r['n_scenario'])
    prob = 2*stats.t.sf(example_r*math.sqrt((n-2)/(1-example_r**2)), n-2)
    adjusted = 4*prob
    assert round(example_r, 3) == float(r['r'])
    assert round(prob, 3) == raw and round(adjusted, 3) == float(r['caption_FDR'])
    label(fig, .047, .269, 'Yes. For example, let r = .5534 in 25 pairs and rank this test first among four with all other p values above .05.', 10.8, TEXT)
    label(fig, .047, .214, f'Raw Pearson p ≈ {prob:.6f}        BH example 4p ≈ {adjusted:.6f}        Rounded .016',
          12, TEAL, True)
    rows.append(dict(label='Hypothetical Pearson and four-test example', r=r['r'], p='', low='', high='',
                     unrounded_r=example_r, assumed_n=n, example_raw=f'{prob:.12g}',
                     example_adjusted=f'{adjusted:.12g}'))
    finish(pdf, fig, 'G_adjustment', rows)


def standard(pdf):
    # Plot the rounded graphical readings without interpolating gaps, assigning
    # a participant identity or treating neighboring pixels as replicates.
    log = Path('verification/waveforms.txt').read_text()
    pattern = (r'^\s*(\d+\.\d)\s+([+-]\d+\.\d+)\s+\[([+-]\d+\.\d+),([+-]\d+\.\d+)\]'
               r'\s+([+-]\d+\.\d+)\s+([+-]\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)$')
    rows = []
    fig = page('H', 'Graphical check', 'FCz median errors favor the opposite color mapping',
               'Absolute error (µV) between the inferred standard in Figures 3a and 4a and the standard plotted in Figure 2s.',
               ['Times in ms. With the base settings, only 366.4 ms is readable in both groups over 150–400 ms. Other gaps are omitted.',
                'These sparse, dependent pixel readings cannot establish a label swap. The panels may use different waveform inputs.'],
               'Figures 3a, 4a   /   Supplementary Figure 2s')
    for i, (group, color, count) in enumerate([('NH', 'red', 13), ('CI', 'blue', 11)]):
        section = log.split('Main '+group+' | compare supplement ')[1]
        block = section.split('Base 150–400 ms | t  implied')[1].split('\n\n')[0]
        vals = re.findall(pattern, block, re.M)
        assert len(vals) == count
        offset = .112+.478*i
        label(fig, offset+.141, .725, f'Main {color} ({group})    /    {count} of 234 columns',
              10.7, NAVY, True, 'center')
        ax = plot(fig, [offset, .262+.427*(13-count)/13, .355, .427*count/13],
                  (-.025, .85), [0,.2,.4,.6,.8], (13-count, 13), False)
        ax.set_yticks([12.5-j for j in range(count)], [a[0] for a in vals])
        ax.tick_params(axis='y', length=0, labelsize=9, pad=6)
        for j, (time, implied, lower, upper, same, other, gap_same, gap_other) in enumerate(vals):
            err1, err2 = [abs(D(implied)-D(target)) for target in (same, other)]
            yy = 12.5-j
            if time == '366.4':
                ax.axhspan(yy-.46, yy+.46, color=WASH, zorder=-3)
                ax.get_yticklabels()[j].set_weight('bold')
            ax.plot([float(err1), float(err2)], [yy]*2, color='#809AA6', lw=1.2)
            ax.plot(float(err1), yy, marker='s', ms=5.2, mfc='white', mec=RED, mew=1.5)
            ax.plot(float(err2), yy, marker='o', ms=4.6, mfc=TEAL, mec=TEAL)
            rows.append(dict(main_legend=group, main_color=color, time_ms=time, implied_uV=implied,
                             implied_low_uV=lower, implied_high_uV=upper, printed_color_uV=same,
                             other_color_uV=other, abs_error_printed_uV=err1, abs_error_other_uV=err2,
                             uncovered_printed_uV=gap_same, uncovered_other_uV=gap_other))
    for pos, name, color, marker in [(.558, 'Printed color', RED, 's'), (.764, 'Other color', TEAL, 'o')]:
        fig.add_artist(Line2D([pos], [.248], transform=fig.transFigure, marker=marker,
                              ms=5.7, mfc='white' if marker == 's' else color, mec=color, mew=1.35))
        label(fig, pos+.016, .248, name, 10, color, True)
    shared = set(r['time_ms'] for r in rows if r['main_legend']=='NH') & set(
        r['time_ms'] for r in rows if r['main_legend']=='CI')
    assert shared == {'366.4'}
    for g in ('CI','NH'):
        totals = [[float(r[key]) for r in rows if r['main_legend'] == g]
                  for key in ('abs_error_printed_uV','abs_error_other_uV')]
        assert np.median(totals[0])>np.median(totals[1]) and np.mean(totals[0])>np.mean(totals[1])
    finish(pdf, fig, 'H_standard', rows)


if __name__ == '__main__':
    with PdfPages(OUT/'atlas.pdf', metadata={
            **PDF_METADATA, 'Title': 'Eight graphical checks of P3 results in children with cochlear implants'}) as book:
        for make in [latency, transposition, span, interpolation, covariance, equivalence, adjustment, standard]:
            make(book)
        assert book.get_pagecount() == 8
    print('Eight audit plates and chart tables rendered.')
