import ast
import json
import math
from pathlib import Path
from statistics import NormalDist
import tempfile
import unittest

import numpy as np
import pandas as pd

from helpers.download_trend_following_data import daily_values, save_series, validate


class DailyFuturesDataTests(unittest.TestCase):
    def test_last_observed_quote_per_source_date(self):
        result = daily_values(
            ["2020-04-21 23:00", "2020-04-20 12:00", "2020-04-20 23:00", "2020-04-22 23:00"],
            [0, 10, -37.63, None],
        )
        self.assertEqual(list(result.index), ["2020-04-20", "2020-04-21"])
        self.assertEqual(list(result.values), [-37.63, 0])

    def test_missing_observations_not_forward_filled(self):
        result = daily_values(["2000-01-01", "2000-01-03", "2000-01-05"], [1, ".", 3])
        self.assertEqual(list(result.index), ["2000-01-01", "2000-01-05"])

    def test_empty_data_rejected(self):
        with self.assertRaises(ValueError):
            daily_values(["2000-01-01"], [None])

    def test_infinity_rejected(self):
        with self.assertRaises(ValueError):
            daily_values(["2000-01-01"], [float("inf")])

    def test_invalid_download_does_not_replace_existing_file(self):
        with tempfile.TemporaryDirectory() as name:
            directory = Path(name)
            save_series(directory, "EXISTING", ["2000-01-01"], [10])
            path = directory / "EXISTING.CSV"
            original = path.read_bytes()
            with self.assertRaises(ValueError):
                save_series(directory, "EXISTING", ["2000-01-01"], [None])
            self.assertEqual(path.read_bytes(), original)
            self.assertFalse(list(directory.glob("*.tmp")))

    def test_csv_round_trip_and_manifest_validation(self):
        with tempfile.TemporaryDirectory() as name:
            directory = Path(name)
            summary = save_series(directory, "CL_TEST", ["2020-04-20", "2020-04-21"], [-37.63, 10])
            record = dict(key="CL_TEST", instrument="CL", provider="test", series_type="futures", **summary)
            (directory / "sources_manifest.json").write_text(json.dumps({"series": [record]}))
            catalog = validate(directory)
            self.assertEqual(catalog.iloc[0].nonpositive_rows, 1)
            frame = pd.read_csv(directory / "CL_TEST.CSV")
            self.assertEqual(list(frame.columns), ["date", "adjusted_price"])
            self.assertEqual(frame.adjusted_price.tolist(), [-37.63, 10])
            (directory / "CL_TEST.CSV").write_text("date,adjusted_price\n2020-04-20,1\n2020-04-21,10\n")
            with self.assertRaises(AssertionError):
                validate(directory)


class TrendSignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '05_TREND_FOLLOWING_FUTURES/05_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == '4fce3aac')
        cls.signals = {'pd': pd}
        exec(''.join(cell['source']), cls.signals)

    def test_filter_warmup_tie_and_sma(self):
        trend = self.signals['trend_filter']
        prices = pd.Series([1., 5., 3., 3.5])
        ema_trend = trend(prices, 1, 3)
        self.assertTrue(pd.isna(ema_trend.iloc[1]))
        self.assertEqual(ema_trend.iloc[2:].tolist(), [-1, 1])
        self.assertEqual(trend(prices, 1, 3, ma_type='sma').iloc[-1], -1)

    def test_inclusive_breakouts_fill_next_close_and_do_not_reverse(self):
        position = self.signals['position']
        prices = pd.Series([10., 11., 11., 13., 12., 12., 9., 8.])
        expected = [0, 0, 0, 1, 1, 1, 0, -1]
        self.assertEqual(position(prices, 1, 2, 2, 2).tolist(), expected)
        self.assertEqual(position(-prices, 1, 2, 2, 2).tolist(), [-value for value in expected])
        self.assertEqual(position(prices, 1, 2, 2, 2, long_only=True).iloc[-1], 0)
        self.assertEqual(position(prices, 1, 2, 2, 2, short_only=True).iloc[3], 0)

    def test_filter_flip_does_not_exit_and_pending_entry_cannot_cross_gap(self):
        position = self.signals['position']
        prices = pd.Series([10., 11., 11., 15., 14., 13., 9., 8., 7.])
        self.assertEqual(self.signals['trend_filter'](prices, 1, 2).iloc[5], -1)
        self.assertEqual(position(prices, 1, 2, 2, 3).tolist(), [0, 0, 0, 1, 1, 1, 1, 0, -1])
        self.assertEqual(position(prices, 1, 2, 2, 3, segment=pd.Series([0] * 3 + [1] * 6),
                                  eligible=pd.Series([False, False, True, False, False, True, True, True, True])).tolist(),
                         [0, 0, 0, 0, 0, 0, -1, -1, -1])


class TrendComparisonTests(unittest.TestCase):
    def setUp(self):
        dates = pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04',
                                '2020-01-05', '2020-01-06', '2020-01-10', '2020-01-20',
                                '2020-01-21'])
        a_dates = dates.delete(6)
        a = pd.DataFrame({'adjusted': [100., 101., 103., 104., 105., 106., 116., 117.],
                          'active': [100., 101., 103., 104., 105., 106., 116., 117.],
                          'segment': [0, 0, 0, 0, 0, 0, 1, 1],
                          'eligible_at_close': [True] * 6 + [False, False]}, index=a_dates)
        b = pd.DataFrame({'adjusted': [200., 201., 203., 204., 205., 206., 207., 208., 209.],
                          'active': [200., 201., 203., 204., 205., 206., 207., 208., 209.],
                          'segment': 0, 'eligible_at_close': True}, index=dates)
        self.dates = dates
        self.directions = {'A': pd.Series([0, 0, 0, 1, 1, 1, 0, 0], index=a_dates),
                           'B': pd.Series(0, index=dates)}
        self.env = {
            'pd': pd, 'np': np, 'futures': {'A': a, 'B': b},
            'contracts': pd.DataFrame({'point_value': [1., 1.], 'currency': ['USD', 'USD']},
                                      index=['A', 'B']),
            'benchmark': pd.Series([100., 101., 103.02, 104., 105., 106., 107., 108., 109.],
                                   index=dates),
            'audit': pd.DataFrame({'first_eligible_close': [dates[0], dates[0]]}, index=['A', 'B']),
            'load_level': lambda *args: pd.Series(0., index=dates),
            'signal_directions': lambda *args: self.directions,
            'SIZING_METHOD': 'volatility', 'INSTRUMENT_RISK_LOOKBACK_SESSIONS': 2,
            'BENCHMARK_RISK_LOOKBACK_SESSIONS': 2, 'CASH_RATE_SERIES': 'cash',
            'INITIAL_NAV_USD': 100_000, 'MA_TYPE': 'ema', 'MA_FAST_SESSIONS': 1,
            'MA_SLOW_SESSIONS': 2, 'ENTRY_LOOKBACK_SESSIONS': 2, 'EXIT_LOOKBACK_SESSIONS': 1,
            'REBALANCY_FREQ_DAYS': 100, 'TARGET_RISK_MULTIPLIER': 1.,
            'TRANSACTION_COST_RATE_BP': .001, 'ANNUAL_ROLL_COST_RATE': 0.,
            'CASH_RATE_MULTIPLIER': 1., 'display': lambda *args: None, 'print': lambda *args: None,
        }
        path = Path(__file__).resolve().parents[1] / '05_TREND_FOLLOWING_FUTURES/05_main.ipynb'
        notebook = json.loads(path.read_text())
        parameters_cell = next(cell for cell in notebook['cells'] if cell['id'] == 'e7ccc257')
        benchmark_cell = next(cell for cell in notebook['cells'] if cell['id'] == '40363c06')
        backtest_cell = next(cell for cell in notebook['cells'] if cell['id'] == '28c72f90')
        parameters = {}
        exec(''.join(parameters_cell['source']), parameters)
        self.env['EQUITY_BENCHMARK_TER'] = parameters['EQUITY_BENCHMARK_TER']
        exec(''.join(benchmark_cell['source']), self.env)
        self.backtest_source = ''.join(backtest_cell['source'])
        exec(self.backtest_source, self.env)

    def test_risk_ready_start_does_not_depend_on_direction(self):
        comparison = self.env['comparison']
        self.assertEqual(comparison.index[0], self.dates[2])
        np.testing.assert_allclose(comparison.iloc[0], [100., 100.])
        self.assertEqual(self.env['cash_start_comparison'].index[0], self.dates[0])
        self.directions['A'][:] = 0
        args = ('ema', 1, 2, 2, 1, 100, 1., .001, 0., 1.)
        self.assertEqual(self.env['run_comparison'](*args).index[0], self.dates[2])

    def test_equity_comparison_matches_the_index_without_a_fee(self):
        for key in ('comparison', 'cash_start_comparison'):
            comparison = self.env[key]
            index = self.env['benchmark'].loc[comparison.index]
            np.testing.assert_allclose(comparison['MSCI World Net Return USD'], index / index.iloc[0] * 100)

    def test_gap_books_held_pnl_then_exit_cost_at_next_mark(self):
        trend = self.env['comparison']['Futures Trend Following']
        self.assertAlmostEqual(trend.loc['2020-01-04'], 99.896)
        self.assertAlmostEqual(trend.loc['2020-01-06'], 101.896)
        self.assertAlmostEqual(trend.loc['2020-01-10'], 101.896)
        self.assertAlmostEqual(trend.loc['2020-01-20'], 111.78)
        self.assertAlmostEqual(trend.loc['2020-01-21'], 111.78)
        exit_row = self.env['gap_exits'].iloc[0]
        self.assertEqual(exit_row['market'], 'A')
        self.assertAlmostEqual(exit_row['contracts'], 1_000.)
        self.assertAlmostEqual(exit_row['estimated_pnl_usd'], 10_000.)
        self.assertAlmostEqual(exit_row['exit_cost_usd'], 116.)
        self.assertEqual(self.env['daily_risk_moves'][7, 0], 0.)

    def test_short_gap_pnl_and_exit_cost_are_signed_correctly(self):
        self.directions['A'] *= -1
        args = ('ema', 1, 2, 2, 1, 100, 1., .001, 0., 1.)
        levels, exits = self.env['run_comparison'](*args, return_gap_exits=True)
        self.assertAlmostEqual(levels.loc['2020-01-20', 'Futures Trend Following'], 87.78)
        self.assertAlmostEqual(exits.iloc[0]['estimated_pnl_usd'], -10_000.)
        self.assertAlmostEqual(exits.iloc[0]['exit_cost_usd'], 116.)

    def test_annual_roll_proxy_accrues_on_prior_open_notional(self):
        args = ('ema', 1, 2, 2, 1, 100, 1., .001)
        without = self.env['run_comparison'](*args, 0., 1.)['Futures Trend Following']
        with_roll = self.env['run_comparison'](*args, .002, 1.)['Futures Trend Following']
        self.assertEqual(with_roll.loc['2020-01-04'], without.loc['2020-01-04'])
        expected_drag = 1_000 * 104 * .002 / 365 / 100_000 * 100
        self.assertAlmostEqual(without.loc['2020-01-05'] - with_roll.loc['2020-01-05'], expected_drag)
        self.assertEqual(with_roll.loc['2020-01-21'], with_roll.loc['2020-01-20'])

    def test_attribution_books_gap_pnl_and_exit_cost_to_the_held_side(self):
        args = ('ema', 1, 2, 2, 1, 100, 1., .001, .002, 1.)
        levels, ledger = self.env['run_comparison'](*args, return_attribution=True)
        self.assertAlmostEqual(ledger.loc['2020-01-20', ('A', 'Long', 'Futures P&L')], 10.)
        self.assertAlmostEqual(ledger.loc['2020-01-20', ('A', 'Long', 'Trading costs')], -.116)
        self.assertAlmostEqual(ledger.loc['2020-01-20', ('A', 'Long', 'Roll drag')],
                               -1_000 * 106 * .002 * 10 / 365 / 1_000)
        self.assertFalse(ledger.xs('Short', level='Side', axis=1).to_numpy().any())
        np.testing.assert_allclose(ledger.sum(axis=1), levels.iloc[:, 0].diff().dropna(), atol=1e-12)

    def test_attribution_splits_a_reversal_and_keeps_cash_unallocated(self):
        self.directions['A'].loc['2020-01-05':'2020-01-06'] = -1
        self.env['load_level'] = lambda *args: pd.Series(3.6, index=self.dates)
        exec(self.backtest_source, self.env)
        args = ('ema', 1, 2, 2, 1, 100, 1., .001, .002, 1.)
        levels, ledger = self.env['run_comparison'](*args, return_attribution=True)
        reversal = ledger.loc['2020-01-05']
        self.assertGreater(reversal['A', 'Long', 'Futures P&L'], 0)
        self.assertEqual(reversal['A', 'Short', 'Futures P&L'], 0)
        self.assertLess(reversal['A', 'Long', 'Trading costs'], 0)
        self.assertLess(reversal['A', 'Short', 'Trading costs'], 0)
        self.assertLess(ledger.loc['2020-01-20', ('A', 'Short', 'Futures P&L')], 0)
        self.assertAlmostEqual(ledger.iloc[0][('Portfolio', 'Unallocated', 'Cash interest')], .01)
        np.testing.assert_allclose(ledger.sum(axis=1), levels.iloc[:, 0].diff().dropna(), atol=1e-12)

    def test_start_and_returns_do_not_depend_on_later_data(self):
        expected = self.env['comparison'].loc[:'2020-01-06'].copy()
        for market in self.env['futures']:
            self.env['futures'][market] = self.env['futures'][market].loc[:'2020-01-06']
            self.directions[market] = self.directions[market].loc[:'2020-01-06']
        self.env['benchmark'] = self.env['benchmark'].loc[:'2020-01-06']
        exec(self.backtest_source, self.env)
        pd.testing.assert_frame_equal(self.env['comparison'], expected)

    def test_holding_remains_open_if_no_later_mark_arrives(self):
        self.env['futures']['A'] = self.env['futures']['A'].loc[:'2020-01-06']
        self.directions['A'] = self.directions['A'].loc[:'2020-01-06']
        exec(self.backtest_source, self.env)
        args = ('ema', 1, 2, 2, 1, 100, 1., .001, .365, 1.)
        levels, exits = self.env['run_comparison'](*args, return_gap_exits=True)
        self.assertTrue(exits.empty)
        self.assertLess(levels.loc['2020-01-21', 'Futures Trend Following'],
                        levels.loc['2020-01-10', 'Futures Trend Following'])


class InteractiveTrendTests(unittest.TestCase):
    def setUp(self):
        import matplotlib.pyplot as plt

        self.calls = []
        self.displayed = []

        def run_comparison(**parameters):
            self.calls.append(parameters)
            return pd.DataFrame({'Futures Trend Following': [100., 100. + parameters['risk_multiplier']],
                                 'MSCI World Net Return USD': [100., 101.]},
                                index=pd.to_datetime(['2020-01-01', '2020-01-02']))

        self.env = {
            'pd': pd, 'plt': plt, 'run_comparison': run_comparison,
            'STRATEGY_COLORS': {'Futures Trend Following': 'green', 'MSCI World Net Return USD': 'purple'},
            'comparison_summary': lambda levels: pd.DataFrame({'Trend': [levels.iloc[-1, 0]]}),
            'format_summary': lambda summary: summary, 'annotate_events': lambda ax: None,
            'display': self.displayed.append,
            'MA_TYPE': 'ema', 'MA_FAST_SESSIONS': 50, 'MA_SLOW_SESSIONS': 100,
            'ENTRY_LOOKBACK_SESSIONS': 100, 'EXIT_LOOKBACK_SESSIONS': 50,
            'REBALANCY_FREQ_DAYS': 1, 'TARGET_RISK_MULTIPLIER': 1.,
            'TRANSACTION_COST_RATE_BP': .0005, 'ANNUAL_ROLL_COST_RATE': .002,
            'CASH_RATE_MULTIPLIER': 1.,
        }
        path = Path(__file__).resolve().parents[1] / '05_TREND_FOLLOWING_FUTURES/05_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == 'c5087939')
        exec(''.join(cell['source']), self.env)

    def test_slider_updates_one_chart_without_creating_pyplot_figures(self):
        import matplotlib.pyplot as plt

        self.assertEqual(len(self.displayed), 1)
        chart = self.env['chart_image']
        initial = chart.value
        figures = plt.get_fignums()
        self.env['controls']['risk_multiplier'].value = 1.25
        self.assertIs(chart, self.env['chart_image'])
        self.assertNotEqual(initial, chart.value)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.calls[-1]['risk_multiplier'], 1.25)
        self.assertEqual(self.calls[-1]['transaction_rate'], .0005)
        self.assertEqual(self.calls[-1]['annual_roll_rate'], .002)
        self.assertEqual(plt.get_fignums(), figures)

    def test_invalid_inputs_report_error_without_recomputing(self):
        self.env['controls']['fast'].value = 100
        self.assertEqual(len(self.calls), 1)
        self.assertIn('Fast MA must be shorter', self.env['update_status'].value)

    def test_backtest_errors_are_visible_and_previous_result_is_retained(self):
        def fail(**parameters):
            raise ValueError('Bad <input>')

        previous = self.env['chart_image'].value
        self.env['run_comparison'] = fail
        self.env['controls']['risk_multiplier'].value = 1.25
        self.assertEqual(self.env['chart_image'].value, previous)
        self.assertIn('Bad &lt;input&gt;', self.env['update_status'].value)
        self.assertIn('Previous results', self.env['update_status'].value)


class TrendSensitivityTests(unittest.TestCase):
    def test_grid_varies_one_parameter_and_uses_matching_benchmark_metrics(self):
        from unittest.mock import patch

        import matplotlib.pyplot as plt
        from matplotlib.ticker import PercentFormatter

        calls = []
        benchmark = {'CAGR': .07, 'Volatility': .16, 'Sharpe ratio': .4}
        sg_benchmark = {'CAGR': .05, 'Volatility': .13, 'Sharpe ratio': .33}
        monthly_calls = []
        baseline_dates = pd.date_range('2020-01-31', periods=3, freq='ME')

        def run_comparison(**parameters):
            calls.append(parameters)
            return parameters

        def sg_monthly_comparison(levels, cash, returns, equity):
            monthly_calls.append((levels, cash, returns, equity))
            return levels, 'matched cash'

        def monthly_comparison_summary(levels, cash):
            self.assertEqual(cash, 'matched cash')
            if isinstance(levels, pd.DataFrame):
                strategy = {'CAGR': .09, 'Volatility': .17, 'Sharpe ratio': .5}
            else:
                strategy = {'CAGR': levels['annual_roll_rate'] + levels['cash_multiplier'],
                            'Volatility': levels['risk_multiplier'] / 10,
                            'Sharpe ratio': levels['rebalance_days'] / 100}
            return pd.DataFrame({'Futures Trend Following': strategy,
                                 'MSCI World Net Return USD': benchmark,
                                 'SG Trend (net)': sg_benchmark})

        env = {'pd': pd, 'np': np, 'plt': plt, 'PercentFormatter': PercentFormatter,
               'STRATEGY_COLORS': {'Futures Trend Following': 'green', 'MSCI World Net Return USD': 'purple',
                                   'SG Trend (net)': 'olive'},
               'run_comparison': run_comparison, 'monthly_comparison_summary': monthly_comparison_summary,
               'sg_monthly_comparison': sg_monthly_comparison, 'sg_comparison': pd.DataFrame(index=baseline_dates),
               'sg_cash': 'matched cash', 'cash_growth': 'daily cash', 'sg_returns': 'SG returns',
               'benchmark': 'equity index', 'MA_TYPE': 'ema', 'MA_FAST_SESSIONS': 50,
               'MA_SLOW_SESSIONS': 100, 'ENTRY_LOOKBACK_SESSIONS': 100,
               'EXIT_LOOKBACK_SESSIONS': 50, 'REBALANCY_FREQ_DAYS': 1,
               'TARGET_RISK_MULTIPLIER': 1., 'TRANSACTION_COST_RATE_BP': .0005,
               'ANNUAL_ROLL_COST_RATE': .002, 'CASH_RATE_MULTIPLIER': 1.}
        path = Path(__file__).resolve().parents[1] / '05_TREND_FOLLOWING_FUTURES/05_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == 'sensitivity-grid')
        with patch.object(plt, 'show'):
            exec(''.join(cell['source']), env)

        axes = env['sensitivity_axes']
        self.assertEqual(axes.shape, (4, 3))
        self.assertEqual(len(calls), 25)
        self.assertEqual(monthly_calls, [(parameters, 'daily cash', 'SG returns', 'equity index')
                                         for parameters in calls])
        call_index = 0
        for row, (parameter, _, values, scale) in enumerate(env['sensitivity_specs']):
            values = sorted(set(values + [env['sensitivity_baseline'][parameter]]))
            results = env['sensitivity_results'][parameter]
            for value in values:
                self.assertEqual(calls[call_index], {**env['sensitivity_baseline'], parameter: value})
                call_index += 1
            np.testing.assert_allclose(results.index, values)
            for column, metric in enumerate(env['sensitivity_metrics']):
                trend_line, benchmark_line, sg_line, baseline_line = axes[row, column].lines
                np.testing.assert_allclose(trend_line.get_xdata(), np.array(values) * scale)
                np.testing.assert_allclose(trend_line.get_ydata(), results[metric])
                np.testing.assert_allclose(benchmark_line.get_ydata(), [benchmark[metric]] * 2)
                np.testing.assert_allclose(sg_line.get_ydata(), [sg_benchmark[metric]] * 2)
                np.testing.assert_allclose(baseline_line.get_xdata(),
                                           [env['sensitivity_baseline'][parameter] * scale] * 2)
        plt.close(env['sensitivity_fig'])


class SGTrendComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '05_TREND_FOLLOWING_FUTURES/05_main.ipynb'
        notebook = json.loads(path.read_text())
        names = {'drawdown', 'cagr', 'ulcer_index', 'average_drawdown_duration', 'max_drawdown',
                 'sg_monthly_comparison', 'monthly_comparison_summary'}
        cls.env = {'pd': pd, 'np': np}
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code':
                tree = ast.parse(''.join(cell['source']))
                definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
                exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), 'exec'), cls.env)

    def setUp(self):
        dates = pd.to_datetime(['2020-01-15', '2020-01-31', '2020-02-28', '2020-03-31', '2020-04-28'])
        self.levels = pd.DataFrame({'Trend': [90., 100., 110., 99., 120.],
                                    'Equity': [90., 100., 105., 110., 120.]}, index=dates)
        self.cash = pd.Series([1., 1., 1.01, 1.02, 1.03], index=dates)
        self.sg = pd.Series([0.5, 0.1, -0.2, 0.5],
                            index=pd.to_datetime(['2020-01-31', '2020-02-29', '2020-03-31', '2020-04-30']))
        self.benchmark = pd.Series(1., index=pd.to_datetime(['2020-04-28', '2020-04-30', '2020-05-01']))

    def test_common_returns_and_partial_terminal_month(self):
        levels, cash = self.env['sg_monthly_comparison'](self.levels, self.cash, self.sg, self.benchmark)
        self.assertEqual(levels.index.tolist(), list(pd.to_datetime(['2020-01-31', '2020-02-29', '2020-03-31'])))
        np.testing.assert_allclose(levels['Trend'], [100, 110, 99])
        np.testing.assert_allclose(levels['SG Trend (net)'], [100, 110, 88])
        np.testing.assert_allclose(cash, [1, 1.01, 1.02])
        summary = self.env['monthly_comparison_summary'](levels, cash)
        self.assertAlmostEqual(summary.loc['Volatility', 'SG Trend (net)'], np.std([0.1, -0.2], ddof=1) * np.sqrt(12))
        self.assertAlmostEqual(summary.loc['Max drawdown', 'SG Trend (net)'], -0.2)

    def test_missing_sg_month_is_not_bridged(self):
        sg = self.sg.drop(pd.Timestamp('2020-03-31'))
        with self.assertRaisesRegex(ValueError, 'Missing observations'):
            self.env['sg_monthly_comparison'](self.levels, self.cash, sg, self.benchmark)

    def test_complete_terminal_month_is_included(self):
        levels = self.levels.rename(index={pd.Timestamp('2020-04-28'): pd.Timestamp('2020-04-30')})
        cash = self.cash.rename(index={pd.Timestamp('2020-04-28'): pd.Timestamp('2020-04-30')})
        result, _ = self.env['sg_monthly_comparison'](levels, cash, self.sg, self.benchmark)
        self.assertEqual(result.index[-1], pd.Timestamp('2020-04-30'))


class TrendModelFunctionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cls.env = {}
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code' and cell.get('id') not in ('89044901', 'trend-comparison-run', 'monthly-active-returns', 'paired-sharpe-comparisons', 'standalone-sharpe-ratios', 'trend-correlations', 'trend-trading-diagnostics', 'trend-summary'):
                exec(''.join(cell['source']), cls.env)

    @staticmethod
    def prices(values):
        return pd.Series(values, index=pd.bdate_range('2020-01-01', periods=len(values)), dtype=float)

    def test_momentum_and_ema_use_close_only_after_warmup(self):
        prices = self.prices([1, 2, 3, 2, 1])
        momentum = self.env['momentum_signal'](prices, {'lookback': 2})
        ema = self.env['ema_signal'](prices, {'fast': 1, 'slow': 3})
        self.assertTrue(momentum.iloc[:2].isna().all())
        self.assertEqual(momentum.iloc[2:].tolist(), [1, 0, -1])
        self.assertTrue(ema.iloc[:2].isna().all())
        self.assertEqual(ema.iloc[2:].tolist(), [1, -1, -1])

    def test_donchian_excludes_current_close_and_preserves_state(self):
        prices = self.prices([1, 2, 3, 4, 4, 3.5, 0, -1, 1, 4])
        result = self.env['donchian_signal'](prices, {'entry': 3, 'exit': 2})
        self.assertTrue(result.iloc[:3].isna().all())
        self.assertEqual(result.iloc[3:].tolist(), [1, 1, 0, -1, -1, 0, 1])
        prices.iloc[8] = 4
        self.assertEqual(self.env['donchian_signal'](prices, {'entry': 3, 'exit': 2}).iloc[8], 1)

    def test_regression_uses_ols_t_statistic_and_flat_zero_variance(self):
        prices = self.prices([1, 3, 2, 5, 4])
        x = np.arange(len(prices), dtype=float)
        design = np.column_stack((np.ones(len(x)), x))
        intercept, slope = np.linalg.lstsq(design, prices.to_numpy(), rcond=None)[0]
        residual = prices.to_numpy() - (intercept + slope * x)
        se = np.sqrt((residual @ residual) / (len(x) - 2) / ((x - x.mean()) @ (x - x.mean())))
        statistic = slope / se
        signal = self.env['regression_signal']
        self.assertEqual(signal(prices, {'lookback': 5, 'threshold': statistic * .99}).iloc[-1], 1)
        self.assertEqual(signal(prices, {'lookback': 5, 'threshold': statistic * 1.01}).iloc[-1], 0)
        self.assertEqual(signal(self.prices([3] * 5), {'lookback': 5, 'threshold': 2}).iloc[-1], 0)
        self.assertEqual(signal(self.prices([1, 2, 3, 4, 5]), {'lookback': 5, 'threshold': 2}).iloc[-1], 1)

    def test_directional_change_retains_state_when_threshold_is_zero(self):
        prices = self.prices([0, 1, 0, 0, 1, 2, 1, 0, 1, 2])
        result = self.env['directional_change_signal'](prices, {'lookback': 2, 'threshold': 1 / np.sqrt(2)})
        self.assertTrue(result.iloc[:3].isna().all())
        self.assertEqual(result.iloc[3:].tolist(), [0, 1, 1, 1, -1, -1, 1])

    def test_kalman_uses_prior_variance_and_filters_incrementally(self):
        signal = self.env['kalman_signal']
        prices = self.prices([0, 1, 0, 2, 4])
        params = {'lookback': 2, 'observation': 1, 'level': .01, 'slope': .001}
        result = signal(prices, params)
        self.assertTrue(result.iloc[:3].isna().all())
        self.assertEqual(result.iloc[3:].tolist(), [0, 1])
        with self.assertRaisesRegex(ValueError, 'variance must be positive'):
            signal(self.prices([1, 1, 1, 1]), params)

    def test_kalman_matches_statsmodels_with_time_varying_noise(self):
        from statsmodels.tsa.statespace.kalman_filter import KalmanFilter

        rng = np.random.default_rng(20)
        prices = self.prices(rng.normal(size=50).cumsum())
        lookback = 4
        variance = prices.diff().shift(1).rolling(lookback).var()
        first = prices.index.get_loc(variance.first_valid_index())
        scales = variance.iloc[first + 1:].to_numpy()
        transition = np.array([[1., 1.], [0., 1.]])
        process = np.diag([.01, .001])
        initial = np.array([prices.iloc[first], 0.])
        initial_covariance = variance.iloc[first] * np.eye(2)
        reference = KalmanFilter(k_endog=1, k_states=2, k_posdef=2)
        reference.bind(prices.iloc[first + 1:].to_numpy().reshape(-1, 1))
        reference.design = np.array([[1., 0.]])
        reference.transition = transition
        reference.selection = np.eye(2)
        reference.obs_cov = scales.reshape(1, 1, -1)
        reference.state_cov = np.stack([s * process for s in np.r_[scales[1:], scales[-1]]], axis=-1)
        reference.initialize_known(transition @ initial,
                                   transition @ initial_covariance @ transition.T + scales[0] * process)
        expected = np.sign(reference.filter().filtered_state[1])
        actual = self.env['kalman_signal'](prices, {'lookback': lookback, 'observation': 1,
                                                   'level': .01, 'slope': .001})
        np.testing.assert_array_equal(actual.iloc[first + 1:].to_numpy(), expected)

    def test_all_signals_are_prefix_causal_and_translation_invariant(self):
        rng = np.random.default_rng(93)
        prices = self.prices(np.cumsum(rng.normal(size=100)))
        cases = [
            ('momentum_signal', {'lookback': 7}), ('ema_signal', {'fast': 3, 'slow': 8}),
            ('donchian_signal', {'entry': 7, 'exit': 3}),
            ('regression_signal', {'lookback': 9, 'threshold': 2}),
            ('kalman_signal', {'lookback': 8, 'observation': 1, 'level': .01, 'slope': .001}),
            ('directional_change_signal', {'lookback': 8, 'threshold': 2}),
        ]
        for name, params in cases:
            with self.subTest(signal=name):
                function = self.env[name]
                full = function(prices, params)
                pd.testing.assert_series_equal(full.iloc[:70], function(prices.iloc[:70], params))
                pd.testing.assert_series_equal(full, function(prices - 100, params))

    def test_equal_class_contributions_and_flat_redistribution(self):
        rng = np.random.default_rng(31)
        values = rng.normal(size=(300, 4))
        values[:, 1] += values[:, 2] * 0.7
        moves = pd.DataFrame(values, columns=list('ABCD'))
        directions = pd.Series([1, -1, 1, 0], index=moves.columns)
        classes = pd.Series(['rates', 'rates', 'equity', 'energy'], index=moves.columns)
        weights = self.env['equal_class_risk_weights'](moves, directions, classes)
        pnl = moves.mul(weights)
        total = pnl.sum(axis=1)
        shares = [pnl.loc[:, classes.eq(label)].sum(axis=1).cov(total) / total.var()
                  for label in ['rates', 'equity']]
        np.testing.assert_allclose(shares, [.5, .5], atol=1e-9)
        self.assertEqual(weights['D'], 0)
        self.assertLess(weights['B'], 0)
        self.assertAlmostEqual(abs(weights['A']) * moves['A'].std(),
                               abs(weights['B']) * moves['B'].std())

    def test_caps_clip_each_market_then_shrink_gross(self):
        markets = list('ABCD')
        contracts = pd.Series([30., -30., 30., 30.], index=markets)
        marks = pd.Series(100., index=markets)
        values = pd.Series(1., index=markets)
        result = self.env['cap_positions'](contracts, marks, values, 1000.)
        self.assertTrue((result.abs() * marks <= 2000).all())
        self.assertLessEqual((result.abs() * marks).sum(), 5000)
        np.testing.assert_array_equal(result, [12., -12., 12., 12.])
        with self.assertRaisesRegex(ValueError, 'notional'):
            self.env['cap_positions'](contracts, marks * 0, values, 1000.)

    def test_rounded_uncapped_positions_meet_equal_class_risk_target(self):
        rng = np.random.default_rng(11)
        changes = rng.normal(size=(81, 3))
        changes[:, 2] += changes[:, 0] * .4
        prices = pd.DataFrame(changes.cumsum(axis=0), columns=list('ABC'),
                              index=pd.bdate_range('2020-01-01', periods=81))
        values = pd.Series(1., index=prices.columns)
        directions = pd.Series([1, -1, 1], index=prices.columns)
        classes = pd.Series(['rates', 'rates', 'equity'], index=prices.columns)
        marks = pd.Series(1., index=prices.columns)
        result = self.env['position_sizing'](prices, values, directions, 1_000_000., .1,
                                              classes, marks, lookback=63)
        pnl = prices.diff().iloc[-63:].mul(result)
        basket = pnl.sum(axis=1)
        share = pnl.loc[:, classes.eq('rates')].sum(axis=1).cov(basket) / basket.var()
        self.assertAlmostEqual(share, .5, delta=.002)
        self.assertLessEqual(basket.std() * np.sqrt(252) / 1_000_000, .1)
        self.assertTrue((np.sign(result) == directions).all())

    def test_sizing_rejects_singular_classes_and_allows_flat(self):
        prices = pd.DataFrame({'A': self.prices([0, 1, 3, 2, 5, 4]),
                               'B': self.prices([0, 1, 3, 2, 5, 4])})
        values = pd.Series({'A': 10., 'B': 10.})
        directions = pd.Series({'A': 1, 'B': -1})
        classes = pd.Series({'A': 'rates', 'B': 'equity'})
        marks = pd.Series({'A': 100., 'B': 100.})
        size = self.env['position_sizing']
        with self.assertRaisesRegex(ValueError, 'singular'):
            size(prices, values, directions, 100_000, .10, classes, marks, lookback=3)
        result = size(prices, values, directions * 0, 100_000, .10, classes, marks, lookback=3)
        self.assertTrue(result.eq(0).all())

    def test_invalid_prices_and_long_gaps_are_rejected_not_filled(self):
        signal = self.env['momentum_signal']
        prices = self.prices([1, 2, 3])
        prices.iloc[1] = np.nan
        with self.assertRaisesRegex(ValueError, 'finite'):
            signal(prices, {'lookback': 1})
        prices = pd.Series([1., 2.], index=pd.to_datetime(['2020-01-01', '2020-01-10']))
        with self.assertRaisesRegex(ValueError, 'gap exceeding'):
            signal(prices, {'lookback': 1})
        with self.assertRaisesRegex(ValueError, 'price panel'):
            self.env['position_sizing'](self.prices([1, 2, 3]), None, None, 1, .1, None, None, lookback=2)


class TrendModelBacktestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cls.source = {
            cell['id']: ''.join(cell['source'])
            for cell in notebook['cells'] if cell['cell_type'] == 'code'
        }

    def setUp(self):
        self.env = {}
        for cell_id in ('research-parameters', '89044901'):
            exec(self.source[cell_id], self.env)

    def test_quarterly_rebalance_occurs_after_month_return(self):
        dates = pd.to_datetime(['2020-01-31', '2020-02-29', '2020-03-31'])
        returns = pd.DataFrame({'equity': [1., 0., 1.], 'bond': [0., 0., 0.]}, index=dates)
        result = self.env['quarterly_portfolio'](returns, [0.6, 0.4])
        np.testing.assert_allclose(result, [0.6, 0., 0.6])

    def test_simulation_rejects_misaligned_active_marks_before_using_them(self):
        prices = pd.DataFrame({'A': [100.], 'B': [200.]}, index=pd.to_datetime(['2020-01-02']))
        with self.assertRaisesRegex(ValueError, 'dates and markets in order'):
            self.env['simulate_strategies'](prices, prices[['B', 'A']], None, None)

    def test_simulation_fills_next_close_and_charges_cost_and_roll(self):
        dates = pd.bdate_range('2020-01-06', periods=7)
        prices = pd.DataFrame({'A': [100., 101., 102., 104., 107., 108., 109.]}, index=dates)
        marks = pd.DataFrame({'A': 100.}, index=dates)
        equity = pd.Series(100., index=dates)
        fed = pd.Series(0., index=dates)
        self.env.update({
            'contracts': pd.DataFrame({'point_value': [1.]}, index=['A']), 'ASSET_CLASSES': {'A': 'equity'},
            'SIGNAL_PARAMETERS': {name: {} for name in ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change')},
            'RISK_LOOKBACK': 2, 'INITIAL_NAV_USD': 1000., 'REBALANCE_DAYS': 7,
            'TRANSACTION_COST_RATE': .01, 'ANNUAL_ROLL_COST_RATE': .365,
            '_positive_integer': lambda value, name: value,
            'get_volatility_target': lambda dates, returns, calendar: pd.Series(.1, index=dates),
            'position_sizing': lambda window, points, signal, nav, target, classes, marks: pd.Series(2., index=window.columns),
            'cap_positions': lambda positions, marks, points, nav: positions,
        })
        for name in ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change'):
            self.env[f'{name}_signal'] = lambda prices, params: pd.Series(1., index=prices.index)
        levels, _, gross, _, _, start, diagnostics = self.env['simulate_strategies'](prices, marks, equity, fed)
        self.assertEqual(start, dates[2])
        np.testing.assert_allclose(levels['momentum'].iloc[:3], [1000., 998., 1003.8])
        self.assertAlmostEqual(gross['momentum'].iloc[1], 200 / 998)
        self.assertEqual(diagnostics['momentum'].loc[dates[3], 'long entries'], 1)
        self.assertEqual(diagnostics['momentum'].loc[dates[3], 'transactions'], 1)
        self.assertAlmostEqual(diagnostics['momentum'].loc[dates[3], 'trading cost'], -2.)
        self.assertAlmostEqual(diagnostics['momentum'].loc[dates[4], 'long'], 6.)
        self.assertAlmostEqual(diagnostics['momentum'].loc[dates[4], 'roll cost'], -.2)
        for invalid in (0., np.inf, np.nan):
            marks.iloc[-1, 0] = invalid
            with self.assertRaisesRegex(ValueError, 'every evaluation close'):
                self.env['simulate_strategies'](prices, marks, equity, fed)

    def test_reversals_resizes_and_attribution(self):
        dates = pd.bdate_range('2020-01-06', periods=8)
        prices = pd.DataFrame({'A': [100., 101., 102., 104., 107., 108., 109., 110.]}, index=dates)
        marks = pd.DataFrame({'A': 100.}, index=dates)
        targets = {dates[2]: 2., dates[3]: -3., dates[4]: -1., dates[5]: 0., dates[6]: 1.}
        names = ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change')
        self.env.update({
            'contracts': pd.DataFrame({'point_value': [1.]}, index=['A']), 'ASSET_CLASSES': {'A': 'equity'},
            'SIGNAL_PARAMETERS': dict.fromkeys(names, {}), 'RISK_LOOKBACK': 2, 'INITIAL_NAV_USD': 1000.,
            'REBALANCE_DAYS': 1, 'TRANSACTION_COST_RATE': .01, 'ANNUAL_ROLL_COST_RATE': 0.,
            '_positive_integer': lambda value, name: value,
            'get_volatility_target': lambda dates, returns, calendar: pd.Series(.1, index=dates),
            'position_sizing': lambda window, points, signal, nav, target, classes, marks: pd.Series(targets[window.index[-1]], index=window.columns),
            'cap_positions': lambda positions, marks, points, nav: positions,
        })
        for name in names:
            self.env[f'{name}_signal'] = lambda prices, params: pd.Series(1., index=prices.index)
        levels, _, _, _, _, _, diagnostics = self.env['simulate_strategies'](
            prices, marks, pd.Series(100., index=dates), pd.Series(0., index=dates))
        daily = diagnostics['momentum']
        self.assertEqual(daily['long entries'].sum(), 2)
        self.assertEqual(daily['short entries'].sum(), 1)
        self.assertEqual(daily['transactions'].sum(), 5)
        self.assertEqual(daily.loc[dates[4], 'short contracts'], 3)
        self.assertAlmostEqual(daily['long'].sum(), 6.)
        self.assertAlmostEqual(daily['short'].sum(), -4.)
        self.assertAlmostEqual(daily['trading cost'].sum(), -11.)
        self.assertAlmostEqual(levels['momentum'].iloc[-1], 991.)
        self.assertAlmostEqual(daily.loc[dates[4], 'turnover'], 500 / 998)

    def test_trading_summary_matches_comparison_anchor(self):
        dates = pd.to_datetime(['2020-01-31', '2020-02-01', '2020-02-28', '2020-03-31'])
        levels = pd.DataFrame({'model': [100., 110., 105., 115.]}, index=dates)
        daily = pd.DataFrame({
            'long': [50., 11., 0., 9.], 'short': [0., 0., -4., 0.], 'cash': [0., 1., 0., 1.],
            'trading cost': [0., -2., 0., 0.], 'roll cost': [0., 0., -1., 0.],
            'long entries': [1, 0, 0, 0], 'short entries': [0, 1, 0, 0],
            'transactions': [1, 1, 0, 0], 'turnover': [9., .1, 0., 0.],
            'long contracts': [99, 0, 2, 4], 'short contracts': [0, 3, 0, 0],
        }, index=dates)
        attribution, trading = self.env['summarize_trading'](
            {'model': daily}, levels, dates[0], dates[-1], 2)
        self.assertAlmostEqual(attribution.loc['model', 'long'], .2)
        self.assertAlmostEqual(attribution.loc['model', 'short'], -.04)
        self.assertAlmostEqual(attribution.loc['model', 'cash'], .02)
        self.assertAlmostEqual(attribution.loc['model', 'trading cost'], -.02)
        self.assertAlmostEqual(attribution.loc['model', 'roll cost'], -.01)
        self.assertAlmostEqual(attribution.loc['model', 'total'], .15)
        self.assertEqual(trading.loc['model', 'long entries'], 0)
        self.assertEqual(trading.loc['model', 'short entries'], 1)
        self.assertAlmostEqual(trading.loc['model', 'annual turnover / NAV'], .6)
        self.assertEqual(trading.loc['model', 'median long contracts'], 2)
        self.assertEqual(trading.loc['model', 'median short contracts'], 0)

    def test_attribution_displays_signed_shares_and_undefined_zero_total(self):
        attribution = pd.DataFrame({
            'long': [2., 2., 1.], 'short': [-.5, -1., -1.], 'cash': [0., 0., 0.],
            'trading cost': [0., 0., 0.], 'roll cost': [0., 0., 0.], 'total': [1., -2., 0.],
        }, index=['gain', 'loss', 'zero'])
        tables = []
        env = {'pd': pd, 'np': np, 'diagnostics': None, 'strategy_levels': None,
               'anchor_month': None, 'end_month': None, 'comparison': [1], 'sample': 'test',
               'summarize_trading': lambda *args: (attribution, pd.DataFrame()),
               'display': tables.append, 'print': lambda *args: None}
        exec(self.source['trend-trading-diagnostics'], env)
        result = tables[0].data
        self.assertEqual(result.loc['gain', 'long / total (%)'], 200.)
        self.assertEqual(result.loc['gain', 'short / total (%)'], -50.)
        self.assertEqual(result.loc['loss', 'long / total (%)'], -100.)
        self.assertEqual(result.loc['loss', 'short / total (%)'], 50.)
        self.assertTrue(pd.isna(result.loc['zero', 'long / total (%)']))
        self.assertTrue(pd.isna(result.loc['zero', 'short / total (%)']))
        self.assertEqual(result.loc['gain', 'total'], 100.)

    def test_reporting_tables_format_missing_values_and_counts(self):
        tables = []
        exposure_source = self.source['trend-comparison-run']
        exposure_source = exposure_source[exposure_source.index('exposure_check = pd.DataFrame({'):
                                          exposure_source.index('wealth = (1 + comparison).cumprod()')]
        env = {
            'pd': pd, 'market_exposure': pd.DataFrame({'model': [1.23456, 2.1]}),
            'gross_exposure': pd.DataFrame({'model': [4., 5.1]}),
            'MAX_MARKET_NOTIONAL_TO_NAV': 2., 'MAX_GROSS_NOTIONAL_TO_NAV': 5.,
            'risk_shares': pd.DataFrame({'strategy': ['model'], 'share': [.23456], 'target': [.2]}),
            'display': tables.append, 'print': lambda *args: None,
        }
        exec(exposure_source, env)
        self.assertIn('>2.100</td>', tables[0].to_html())
        self.assertIn('>1</td>', tables[0].to_html())
        self.assertIn('>0.0346</td>', tables[1].to_html())

        tables.clear()
        attribution = pd.DataFrame({'long': [0.1234], 'short': [0.0], 'total': [np.nan]}, index=['model'])
        trading = pd.DataFrame({
            'long entries': [3], 'short entries': [1], 'transactions': [4],
            'annual turnover / NAV': [2.345], 'median long contracts': [2.5],
            'median short contracts': [np.nan],
        }, index=['model'])
        env = {'pd': pd, 'np': np, 'diagnostics': None, 'strategy_levels': None,
               'anchor_month': None, 'end_month': None, 'comparison': [1], 'sample': 'test',
               'summarize_trading': lambda *args: (attribution, trading),
               'display': tables.append, 'print': lambda *args: None}
        exec(self.source['trend-trading-diagnostics'], env)
        self.assertIn('>12.34</td>', tables[0].to_html())
        self.assertIn('>—</td>', tables[0].to_html())
        self.assertIn('>3</td>', tables[1].to_html())
        self.assertIn('>2.50</td>', tables[1].to_html())
        self.assertIn('>—</td>', tables[1].to_html())

    def test_summary_includes_initial_wealth_in_drawdown(self):
        dates = pd.date_range('2020-01-31', periods=3, freq='ME')
        returns = pd.DataFrame({'equity': [-.5, 0., 0.]}, index=dates)
        cash = pd.Series(0., index=dates)
        summary = self.env['summary_metrics'](returns, cash, returns['equity'])
        self.assertAlmostEqual(summary.loc['equity', 'Max drawdown'], -.5)
        self.assertAlmostEqual(summary.loc['equity', 'CAGR'], .5 ** 4 - 1)
        self.assertTrue(pd.isna(summary.loc['equity', 'Information ratio']))

    def test_summary_compounds_returns_and_excludes_partial_calendar_years(self):
        dates = pd.date_range('2019-12-31', '2021-01-31', freq='ME')
        returns = pd.DataFrame({'equity': [-.5, .1, -.2] + [0.] * 10 + [-.5]}, index=dates)
        cash = pd.Series(0., index=dates)
        summary = self.env['summary_metrics'](returns, cash, returns['equity'])
        self.assertAlmostEqual(summary.loc['equity', 'Cumulative return'], -.78)
        self.assertAlmostEqual(summary.loc['equity', 'Worst calendar-year return'], -.12)

    def test_monthly_comparison_rejects_nonpositive_or_infinite_levels(self):
        dates = pd.date_range('2020-01-31', periods=3, freq='ME')
        equity = pd.Series(100., index=pd.date_range('2020-01-31', '2020-04-01'))
        levels = pd.Series(1., index=dates)
        for invalid in (0., -1., np.inf):
            with self.assertRaisesRegex(ValueError, 'complete, finite and positive levels'):
                self.env['make_monthly_returns'](levels.to_frame('model'), levels, equity,
                                                 pd.Series([1., invalid, 1.], index=dates))

    def test_final_summary_uses_daily_anchor_and_monthly_portfolio(self):
        months = pd.to_datetime(['2020-02-29', '2020-03-31'])
        comparison = pd.DataFrame({
            'trend: momentum': [-.1, .2], '100% equities': [.1, -.1],
            '60/40': [-.1, .1], '60/20/20: momentum': [-.05, .1],
        }, index=months)
        levels = pd.DataFrame({'momentum': [150., 100., 80., 90., 108.]},
                              index=pd.to_datetime(['2020-01-30', '2020-01-31', '2020-02-03', '2020-02-28', '2020-03-31']))
        tables = []
        env = {'pd': pd, 'comparison': comparison, 'strategy_levels': levels,
               'anchor_month': pd.Timestamp('2020-01-31'), 'end_month': months[-1],
               'SIGNAL_PARAMETERS': {'momentum': {}}, 'sample': 'test',
               'monthly_metrics': self.env['summary_metrics'](comparison, pd.Series(0., index=months),
                                                              comparison['100% equities']),
               'display': tables.append, 'print': lambda *args: None}
        exec(self.source['trend-summary'], env)
        summary = env['performance_summary']
        self.assertAlmostEqual(summary.loc['momentum', 'Standalone max drawdown, daily (%)'], -20.)
        self.assertAlmostEqual(summary.loc['momentum', 'Monthly equity correlation'], -1.)
        self.assertAlmostEqual(summary.loc['momentum', 'Portfolio max drawdown, monthly (%)'], -5.)
        self.assertAlmostEqual(summary.loc['60/40 benchmark', 'Portfolio max drawdown, monthly (%)'], -10.)
        self.assertTrue(pd.isna(summary.loc['60/40 benchmark', 'Standalone CAGR (%)']))
        self.assertEqual(len(tables), 1)

    def test_growth_and_rolling_charts_include_both_benchmarks(self):
        from unittest.mock import patch
        import matplotlib

        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        dates = pd.date_range('2015-01-31', periods=72, freq='ME')
        names = [f'trend: {name}' for name in ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change')]
        names += ['100% equities', '60/40', '60/20/20: momentum']
        returns = pd.DataFrame(.01, index=dates, columns=names)
        plots = []
        titles = []
        tables = []

        def capture_plot():
            ax = plt.gcf().axes[0]
            plots.append(ax.get_legend_handles_labels()[1])
            titles.append(ax.get_title())
            plt.close(plt.gcf())

        source = self.source['trend-comparison-run']
        source = source[source.index('wealth = (1 + comparison).cumprod()'):]
        env = {'comparison': returns, 'anchor_month': dates[0] - pd.offsets.MonthEnd(1),
               'ROLLING_YEARS': (1, 3, 5), 'np': np, 'plt': plt,
               'monthly': pd.DataFrame({'cash': 0., 'equity': 0.}, index=dates),
               'summary_metrics': lambda *args: pd.DataFrame(),
               'display': lambda table: tables.append(table), 'print': lambda *args: None}
        with patch.object(plt, 'show', side_effect=capture_plot):
            exec(source, env)
        self.assertEqual(len(plots), 7)
        self.assertIn('Trend strategies: 5-year rolling annualized return', titles)
        self.assertNotIn('Portfolios: 5-year rolling annualized return', titles)
        self.assertIn('Portfolios: 1-year rolling annualized return', titles)
        self.assertIn('Portfolios: 3-year rolling annualized return', titles)
        self.assertIn('60/20/20: momentum', tables[-1].data.index)
        self.assertIn('>13</td>', tables[-1].to_html())
        for labels in plots:
            self.assertEqual(labels.count('100% equities'), 1)
            self.assertEqual(labels.count('60/40'), 1)
        for labels in plots[::2]:
            self.assertEqual(labels[:6], names[:6])

        plots.clear()
        titles.clear()
        tables.clear()
        env['ROLLING_YEARS'] = self.env['ROLLING_YEARS']
        with patch.object(plt, 'show', side_effect=capture_plot):
            exec(source, env)
        self.assertIn('Trend strategies: 5-year rolling annualized return', titles)
        self.assertIn('60/20/20: momentum', tables[-1].data.index)

    def test_annual_active_returns_compound_and_show_dated_events(self):
        from unittest.mock import patch
        import matplotlib.pyplot as plt

        names = ['momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change']
        dates = pd.date_range('2002-02-28', periods=266, freq='ME')
        benchmark = np.linspace(-.05, .05, len(dates))
        comparison = pd.DataFrame({'60/40': benchmark}, index=dates)
        for i, name in enumerate(names):
            comparison[f'60/20/20: {name}'] = benchmark + (i - 2) * .01
        displayed = []
        env = {'comparison': comparison, 'SIGNAL_PARAMETERS': dict.fromkeys(names), 'plt': plt,
               'np': np, 'pd': pd, 'display': displayed.append}
        exec(self.source['economic-events'], env)
        with patch.object(plt, 'show'):
            exec(self.source['monthly-active-returns'], env)
        actual = env['annual_active_returns']
        fig = env['fig']
        self.assertEqual(actual.shape, (21, 6))
        self.assertEqual(actual.index[0], pd.Timestamp('2003-12-31'))
        self.assertEqual(actual.index[-1], pd.Timestamp('2023-12-31'))
        for i, name in enumerate(names):
            self.assertEqual(len(fig.axes[i].patches), 21)
            for j, date in enumerate(actual.index):
                rows = comparison.loc[str(date.year)]
                expected = (1 + rows[f'60/20/20: {name}']).prod() - (1 + rows['60/40']).prod()
                self.assertAlmostEqual(actual.iloc[j, i], expected)
                self.assertAlmostEqual(fig.axes[i].patches[j].get_height(), expected * 100)
            self.assertEqual(fig.axes[i].get_title(), name)
            self.assertEqual(fig.axes[i].get_ylim(), fig.axes[0].get_ylim())
            self.assertEqual(len(fig.axes[i].lines), len(env['visible_events']) + 1)
            self.assertEqual([text.get_text() for text in fig.axes[i].texts],
                             [f'{date:%b %Y}\n{label}' for date, label, _ in env['visible_events']])
            self.assertTrue(all(text.get_fontsize() >= 8 and text.get_rotation() == 90
                                for text in fig.axes[i].texts))
            self.assertEqual([line.get_xdata()[0] for line in fig.axes[i].lines[1:]],
                             [date for date, _, _ in env['visible_events']])
        self.assertIn('percentage points', fig._supylabel.get_text())
        self.assertIn('2008-09-15', displayed[0].data)
        self.assertIn('Lehman bankruptcy', displayed[0].data)
        event_dates = pd.DatetimeIndex([date for date, _, _ in env['visible_events']])
        self.assertTrue(event_dates.is_monotonic_increasing)
        self.assertEqual(len(event_dates), 10)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        for ax in fig.axes:
            boxes = [text.get_window_extent(renderer) for text in ax.texts]
            for i, box in enumerate(boxes):
                self.assertTrue(ax.bbox.contains(box.x0, box.y0) and ax.bbox.contains(box.x1, box.y1))
                self.assertTrue(all(not box.overlaps(other) for other in boxes[i + 1:]))
        plt.close(fig)

        for invalid in (comparison.drop(dates[12]), comparison.assign(**{'60/40': np.nan})):
            env['comparison'] = invalid
            with self.assertRaisesRegex(ValueError, 'complete, consecutive monthly returns'):
                exec(self.source['monthly-active-returns'], env)

        env['comparison'] = comparison.iloc[:11]
        with self.assertRaisesRegex(ValueError, 'At least one complete calendar year'):
            exec(self.source['monthly-active-returns'], env)

    def test_correlation_matrix_and_rolling_equity_plots(self):
        from unittest.mock import patch
        import matplotlib

        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        dates = pd.date_range('2020-01-31', periods=15, freq='ME')
        rng = np.random.default_rng(42)
        equity = rng.normal(size=len(dates))
        names = ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change')
        comparison = pd.DataFrame({f'trend: {name}': rng.normal(size=len(dates)) for name in names}, index=dates)
        comparison['trend: momentum'] = equity
        comparison['trend: ema'] = -equity
        comparison['trend: donchian'] = 0.
        comparison['100% equities'] = equity
        comparison['60/40'] = rng.normal(size=len(dates))
        comparison['60/20/20: momentum'] = rng.normal(size=len(dates))
        env = {'pd': pd, 'np': np, 'plt': plt, 'comparison': comparison,
               'SIGNAL_PARAMETERS': dict.fromkeys(names)}
        exec(self.source['economic-events'], env)
        figures = []

        def capture_plot():
            fig = plt.gcf()
            figures.append(fig)
            plt.close(fig)

        with patch.object(plt, 'show', side_effect=capture_plot):
            exec(self.source['trend-correlations'], env)
        self.assertEqual(env['correlations'].shape, (8, 8))
        self.assertNotIn('60/20/20: momentum', env['correlations'].columns)
        self.assertAlmostEqual(env['correlations'].loc['trend: momentum', '100% equities'], 1.)
        self.assertAlmostEqual(env['correlations'].loc['trend: ema', '100% equities'], -1.)
        rolling = env['rolling_correlations']
        self.assertTrue(rolling.iloc[:11].isna().all().all())
        np.testing.assert_allclose(rolling['trend: momentum'].iloc[11:], 1.)
        np.testing.assert_allclose(rolling['trend: ema'].iloc[11:], -1.)
        self.assertTrue(rolling['trend: donchian'].isna().all())
        self.assertEqual(len(figures), 2)
        self.assertEqual(figures[0].axes[0].images[0].get_array().shape, (8, 8))
        self.assertEqual(len(figures[1].axes), 1)
        self.assertEqual(len(figures[1].axes[0].get_legend().get_texts()), 6)
        event_date = pd.Timestamp('2020-03-11')
        self.assertEqual([text.get_text() for text in figures[1].axes[0].texts],
                         ['Mar 2020\nCOVID-19 pandemic'])
        self.assertGreaterEqual(figures[1].axes[0].texts[0].get_fontsize(), 8)
        self.assertEqual(figures[1].axes[0].lines[-1].get_xdata()[0], event_date)

        env['comparison'] = comparison.drop(dates[5])
        with self.assertRaisesRegex(ValueError, 'consecutive monthly'):
            exec(self.source['trend-correlations'], env)

    def test_daily_breach_queues_reduction_at_next_close(self):
        for cell_id in ('input-validation', 'position-sizing'):
            exec(self.source[cell_id], self.env)
        dates = pd.bdate_range('2020-01-06', periods=7)
        prices = pd.DataFrame({'A': [100.] * len(dates)}, index=dates)
        marks = pd.DataFrame({'A': [100., 100., 100., 100., 300., 300., 300.]}, index=dates)
        self.env.update({
            'contracts': pd.DataFrame({'point_value': [1.]}, index=['A']),
            'ASSET_CLASSES': {'A': 'equity'},
            'SIGNAL_PARAMETERS': {name: {} for name in ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change')},
            'RISK_LOOKBACK': 2, 'INITIAL_NAV_USD': 1000., 'REBALANCE_DAYS': 100,
            'TRANSACTION_COST_RATE': 0., 'ANNUAL_ROLL_COST_RATE': 0.,
            'get_volatility_target': lambda dates, returns, calendar: pd.Series(.1, index=dates),
            'position_sizing': lambda window, points, signal, nav, target, classes, marks: pd.Series(10., index=window.columns),
        })
        for name in ('momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change'):
            self.env[f'{name}_signal'] = lambda prices, params: pd.Series(1., index=prices.index)
        equity = pd.Series(100., index=dates)
        fed = pd.Series(0., index=dates)
        _, _, gross, markets, _, _, _ = self.env['simulate_strategies'](prices, marks, equity, fed)
        self.assertEqual(gross.loc[dates[4], 'momentum'], 3.)
        self.assertEqual(markets.loc[dates[5], 'momentum'], 1.8)


class StandaloneSharpeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scipy.stats import kurtosis, norm, skew

        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == 'standalone-sharpe-ratios')
        cls.source = ''.join(cell['source'])
        tree = ast.parse(cls.source)
        definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)], type_ignores=[])
        cls.env = {'np': np, 'pd': pd, 'skew': skew, 'kurtosis': kurtosis, 'norm': norm}
        exec(compile(definitions, str(path), 'exec'), cls.env)

    def setUp(self):
        rng = np.random.default_rng(42)
        self.returns = pd.DataFrame(
            rng.lognormal(-0.03, 0.1, (60, 6)) - 1,
            index=pd.date_range('2010-01-31', periods=60, freq='ME'),
            columns=list('abcdef'),
        )

    def test_psr_matches_independent_formula(self):
        result = self.env['standalone_sharpe_ratios'](self.returns)
        sharpes = self.returns.mean() / self.returns.std(ddof=1)
        normal = NormalDist()
        self.assertEqual(list(result.columns), ['Annualized Sharpe', 'PSR (zero hurdle)'])
        for name in self.returns:
            x = self.returns[name].to_numpy()
            centered = x - x.mean()
            m2 = np.mean(centered ** 2)
            skewness = np.mean(centered ** 3) / m2 ** 1.5
            kurtosis = np.mean(centered ** 4) / m2 ** 2
            sr = sharpes[name]
            scale = math.sqrt((len(x) - 1) / (1 - skewness * sr + (kurtosis - 1) * sr ** 2 / 4))
            self.assertAlmostEqual(result.loc[name, 'Annualized Sharpe'], sr * math.sqrt(12))
            self.assertAlmostEqual(result.loc[name, 'PSR (zero hurdle)'], normal.cdf(sr * scale))

    def test_invalid_months_or_zero_volatility_are_rejected(self):
        calculate = self.env['standalone_sharpe_ratios']
        for invalid in (self.returns.drop(self.returns.index[2]), self.returns.iloc[:, :5],
                        self.returns.assign(a=np.nan)):
            with self.assertRaisesRegex(ValueError, 'six unique strategies'):
                calculate(invalid)
        with self.assertRaisesRegex(ValueError, 'nonzero'):
            calculate(self.returns.assign(a=0.01))

    def test_reporting_cell_uses_aligned_cash_for_all_standalone_strategies(self):
        names = list(self.returns.columns)
        comparison = self.returns.rename(columns=lambda name: f'trend: {name}')
        cash = pd.Series(np.linspace(0, 0.002, len(comparison)), index=comparison.index)
        env = dict(self.env, SIGNAL_PARAMETERS=dict.fromkeys(names), comparison=comparison,
                   monthly=pd.DataFrame({'cash': cash}), display=lambda value: None)
        exec(self.source, env)
        expected = comparison.sub(cash, axis=0)
        pd.testing.assert_frame_equal(env['standalone_excess'], expected)
        self.assertEqual(list(env['standalone_results'].index), list(comparison.columns))


class PairedSharpeBootstrapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == 'paired-sharpe-comparisons')
        tree = ast.parse(''.join(cell['source']))
        definitions = ast.Module(body=[node for node in tree.body if isinstance(node, ast.FunctionDef)], type_ignores=[])
        cls.env = {'np': np, 'pd': pd}
        exec(compile(definitions, str(path), 'exec'), cls.env)

    def setUp(self):
        rng = np.random.default_rng(42)
        common = rng.normal(0.004, 0.03, 60)
        self.returns = pd.DataFrame({
            'a': common + rng.normal(0.002, 0.01, 60),
            'b': common + rng.normal(-0.001, 0.01, 60),
            'base': common,
        }, index=pd.date_range('2010-01-31', periods=60, freq='ME'))

    def test_bootstrap_matches_observed_differences_and_preserves_pairing(self):
        calculate = self.env['paired_sharpe_bootstrap']
        result = calculate(self.returns, ['a', 'b'], ['base'], 3, resamples=200, seed=12)
        expected = self.returns.mean() / self.returns.std(ddof=1) * np.sqrt(12)
        self.assertAlmostEqual(result.loc[('base', 'a'), 'Sharpe difference'], expected['a'] - expected['base'])
        self.assertEqual(result.index.names, ['Benchmark', 'Strategy'])
        self.assertTrue(result.equals(calculate(self.returns, ['a', 'b'], ['base'], 3, resamples=200, seed=12)))
        self.assertTrue((result['95% CI lower'] < result['95% CI upper']).all())
        scaled = self.returns * 2
        pd.testing.assert_frame_equal(result, calculate(scaled, ['a', 'b'], ['base'], 3, resamples=200, seed=12))

    def test_reporting_keeps_full_adjustment_family_but_only_displays_6040(self):
        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cell = next(cell for cell in notebook['cells'] if cell['id'] == 'paired-sharpe-comparisons')
        tree = ast.parse(''.join(cell['source']))
        reporting = ast.Module(body=[node for node in tree.body if not isinstance(node, ast.FunctionDef)], type_ignores=[])
        names = ['momentum', 'ema', 'donchian', 'regression', 'kalman', 'directional_change']
        strategies = [f'60/20/20: {name}' for name in names]
        benchmarks = ['60/40', '100% equities', '60/20/20: cash control']
        dates = self.returns.index
        comparison = pd.DataFrame(0.01, index=dates, columns=strategies + benchmarks[:2])
        monthly = pd.DataFrame(0.001, index=dates, columns=['equity', 'bond', 'cash'])
        calls, printed = [], []

        def bootstrap(excess, strategy_names, benchmark_names, block_length):
            calls.append((list(strategy_names), list(benchmark_names), block_length))
            index = pd.MultiIndex.from_product([benchmark_names, strategy_names], names=['Benchmark', 'Strategy'])
            return pd.DataFrame({'Sharpe difference': range(len(index))}, index=index)

        env = {'pd': pd, 'SIGNAL_PARAMETERS': dict.fromkeys(names), 'comparison': comparison,
               'monthly': monthly, 'quarterly_portfolio': lambda returns, weights: returns['cash'],
               'paired_sharpe_bootstrap': bootstrap, 'print': lambda *args: printed.append(' '.join(map(str, args)))}
        exec(compile(reporting, str(path), 'exec'), env)
        self.assertEqual(calls, [(strategies, benchmarks, 6)])
        self.assertEqual(len(env['sharpe_results']), 18)
        self.assertEqual(printed[-1].count('60/20/20:'), 6)
        self.assertIn('60/40', printed[-1])
        self.assertNotIn('100% equities', printed[-1])
        self.assertNotIn('cash control', printed[-1])
        self.assertIn('including 12 not shown', printed[1])

    def test_stepdown_matches_direct_maximum_calculation(self):
        observed = np.array([1.2, 2.1, -0.2])
        draws = np.array([[0.5, 2.5, 0.], [1.4, 0.1, 0.7], [0.2, -1., -0.5], [2., 1., 0.]])
        order = np.argsort(-observed)
        expected = np.zeros(3)
        previous = 0.
        for rank, index in enumerate(order):
            exceedances = sum(max(row[order[rank:]]) >= observed[index] for row in draws)
            previous = max(previous, (1 + exceedances) / (len(draws) + 1))
            expected[index] = previous
        np.testing.assert_allclose(self.env['stepdown_adjusted_p'](observed, draws), expected)

    def test_paired_hac_matches_direct_influence_calculation(self):
        values = self.returns[['a', 'base']].to_numpy()
        influences = []
        for column in values.T:
            centered = column - column.mean()
            variance = column.var(ddof=1)
            sharpe = column.mean() / np.sqrt(variance)
            influences.append(centered / np.sqrt(variance) - sharpe * (centered ** 2 - variance) / (2 * variance))
        paired = influences[0] - influences[1]
        paired -= paired.mean()
        n = len(paired)
        long_run = np.dot(paired, paired) / n
        for lag in (1, 2):
            long_run += 2 * (1 - lag / 3) * np.dot(paired[lag:], paired[:-lag]) / n
        _, standard_error = self.env['sharpe_difference_statistics'](values[None, :, :], [0], [1], 2)
        self.assertAlmostEqual(standard_error[0, 0], np.sqrt(12 * long_run / n))

    def test_invalid_samples_and_identical_comparisons_are_rejected(self):
        calculate = self.env['paired_sharpe_bootstrap']
        with self.assertRaisesRegex(ValueError, 'consecutive'):
            calculate(self.returns.drop(self.returns.index[4]), ['a'], ['base'], 3, 100)
        identical = self.returns.copy()
        identical['a'] = identical['base']
        with self.assertRaisesRegex(ValueError, 'HAC variance'):
            calculate(identical, ['a'], ['base'], 3, 100)
        with self.assertRaisesRegex(ValueError, 'Block length'):
            calculate(self.returns, ['a'], ['base'], 0, 100)


class BenchmarkVolatilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / '06_TREND_MODELS/06_main.ipynb'
        notebook = json.loads(path.read_text())
        cls.env = {}
        for cell_id in ('research-parameters', 'benchmark-volatility'):
            cell = next(cell for cell in notebook['cells'] if cell['id'] == cell_id)
            exec(''.join(cell['source']), cls.env)

    def setUp(self):
        self.env['VOLATILITY_TARGET'] = None
        self.calendar = pd.bdate_range('2019-12-30', '2021-03-05')
        equity = np.arange(len(self.calendar), dtype=float) / 10000
        self.returns = pd.Series(equity, index=self.calendar)
        self.date = pd.Timestamp('2021-01-04')

    def test_equity_target_uses_prior_calendar_year(self):
        calculate = self.env['get_volatility_target']
        target = calculate([self.date], self.returns, self.calendar)
        expected = self.returns.loc['2020-01-04':'2021-01-03'].std(ddof=1) * np.sqrt(252)
        self.assertAlmostEqual(target.loc[self.date], expected)
        changed = self.returns.copy()
        changed.loc[self.date] = 100
        self.assertEqual(calculate([self.date], changed, self.calendar).iloc[0], target.iloc[0])

    def test_fixed_target_requires_no_equity_data_or_warmup(self):
        calculate = self.env['get_volatility_target']
        dates = pd.to_datetime(['2020-01-02', '2020-01-09'])
        for value in (0.10, 0):
            self.env['VOLATILITY_TARGET'] = value
            np.testing.assert_allclose(calculate(dates), [value, value])

    def test_missing_session_and_insufficient_history_are_unavailable(self):
        calculate = self.env['get_volatility_target']
        missing = self.returns.drop(pd.Timestamp('2020-05-12'))
        target = calculate([pd.Timestamp('2020-12-31'), self.date], missing, self.calendar)
        self.assertTrue(target.isna().all())

    def test_invalid_target_or_calendar_is_rejected(self):
        calculate = self.env['get_volatility_target']
        for value in (-0.1, np.inf, np.nan, True, '10%'):
            self.env['VOLATILITY_TARGET'] = value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'VOLATILITY_TARGET'):
                calculate([self.date])
        self.env['VOLATILITY_TARGET'] = None
        with self.assertRaisesRegex(ValueError, 'Trading calendar'):
            calculate([self.date], self.returns, self.calendar[::-1])


if __name__ == "__main__":
    unittest.main()
