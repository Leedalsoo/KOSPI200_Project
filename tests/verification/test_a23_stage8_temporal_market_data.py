import hashlib
import json
import unittest
from pathlib import Path

from verification.a23_stage8_temporal_market_data import _canonical, build_rows
from application.strategy_hub.hub import StrategyHub
from contracts.types import CanonicalMarketTick
from core.domain.market_models import MarketState
from core.strategy.contracts import AnalyticsMetric, AnalyticsSnapshot, AnalyticsStatus, StrategyContext, StrategyInput
from core.strategy.registry import StrategyRegistry
from core.strategy.track1_tail_defense import Track1Input, Track1TailDefense
from core.strategy.track3_statistical_arbitrage import Track3MarketInput, Track3StatisticalArbitrage
from core.strategy.track4_gamma_scalping import Track4GammaScalping, Track4MarketInput
from core.strategy.track6_daily_tail_insurance import Track6DailyTailInsurance, Track6ExecutionInput, Track6OptionMark
from core.strategy.track8_macro_regime_monthly_strangle import Track8MacroRegimeMonthlyStrangle
from core.strategy.track7_volatility_skew_weekly_insurance import Track7ExecutionInput, Track7VolatilitySkewWeeklyInsurance
from core.strategy.track5_gap_divergence import Track5ExecutionInput, Track5GapDivergence
from core.strategy.track2_asymmetric_trap import Track2AsymmetricTrap
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "synthetic" / "a23_stage8_temporal_strategy_scenarios_v1.json"


class Stage8TemporalMarketDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
        cls.rows = build_rows(cls.config)

    def test_all_nine_strategies_have_six_time_ordered_market_events(self):
        self.assertEqual(9, len({row["strategy_id"] for row in self.rows}))
        self.assertEqual(54, len(self.rows))
        for strategy_id in {row["strategy_id"] for row in self.rows}:
            selected = [row for row in self.rows if row["strategy_id"] == strategy_id]
            self.assertEqual([1, 2, 3, 4, 5, 6], [row["event_index"] for row in selected])
            times = [row["event_time"] for row in selected]
            self.assertEqual(times, sorted(times))

    def test_seed_reproduces_identical_rows_and_hashes(self):
        self.assertEqual(self.rows, build_rows(self.config))
        self.assertEqual(
            self.rows,
            build_rows({**self.config, "seed": self.config["seed"]}),
        )

    def test_every_row_has_synthetic_provenance_and_valid_hash(self):
        for row in self.rows:
            self.assertEqual("ASSUMED_SYNTHETIC", row["classification"])
            self.assertEqual(self.config["seed"], row["seed"])
            self.assertEqual(self.config["generator_version"], row["generator_version"])
            self.assertEqual("Asia/Seoul", row["timezone"])
            unhashed = {key: value for key, value in row.items() if key != "row_sha256"}
            self.assertEqual(hashlib.sha256(_canonical(unhashed)).hexdigest(), row["row_sha256"])

    def test_event_identity_is_unique_and_timestamps_are_timezone_aware(self):
        ids = [row["event_id"] for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        for row in self.rows:
            self.assertTrue(row["event_time"].endswith("+09:00"))

    def test_no_real_market_or_execution_authority_is_present(self):
        self.assertFalse(self.config["safety"]["real_market_data_included"])
        self.assertFalse(self.config["safety"]["real_preserved_mixed"])
        self.assertFalse(self.config["safety"]["orders_enabled"])
        self.assertEqual(0, self.config["safety"]["new_entries_allowed"])
        self.assertIsNone(self.config["safety"]["capital_and_loss_limits"])
        self.assertTrue(all(row["classification"] == "ASSUMED_SYNTHETIC" for row in self.rows))

    def test_s4_and_s5_keep_their_declared_validation_boundaries(self):
        by_name = {row["strategy_name"]: row for row in self.rows if row["event_index"] == 1}
        self.assertIn("ISOLATED_ONLY", by_name["S4"]["gate_note"])
        self.assertIn("CONFLICT", by_name["S5"]["gate_note"])

    def test_s1_generates_natural_put_and_call_signals_from_temporal_market_path(self):
        strategy = Track1TailDefense(runtime_config_verified=True, risk_limits_available=True)
        registry = StrategyRegistry()
        registry.register(strategy)
        hub = StrategyHub(registry, ((strategy.strategy_id, "1.2.0"),))
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S1"]:
            observed = __import__("datetime").datetime.fromisoformat(row["event_time"])
            tick = CanonicalMarketTick(
                instrument_id="KOSPI200_ASSUMED_SYNTHETIC",
                observed_at=observed,
                price=__import__("decimal").Decimal(str(row["market"]["underlying_price"])),
            )
            payload = Track1Input(
                current_time=observed,
                days_to_expiry=10,
                reference_point=__import__("decimal").Decimal("100"),
                reference_point_verified=True,
                open_short_quantity=0,
                pending_short_quantity=0,
                exposure_snapshot_verified=True,
                dte_basis_verified=True,
            )
            context = StrategyContext(
                market_state=MarketState(as_of=observed, ticks={tick.instrument_id: tick}, quality={}),
                strategy_id=strategy.strategy_id,
                input=StrategyInput(payload=payload),
            )
            result = hub.run({strategy.strategy_id: context})
            self.assertFalse(result.failures)
            signals_by_event[row["event_id"]] = tuple(result.signals)
        self.assertEqual((), signals_by_event["S1-T1"])
        self.assertEqual((), signals_by_event["S1-T2"])
        self.assertEqual(1, len(signals_by_event["S1-T3"]))
        self.assertEqual("PUT", signals_by_event["S1-T3"][0].execution_proposal.option_type)
        self.assertEqual((), signals_by_event["S1-T4"])
        self.assertEqual((), signals_by_event["S1-T5"])
        self.assertEqual(1, len(signals_by_event["S1-T6"]))
        self.assertEqual("CALL", signals_by_event["S1-T6"][0].execution_proposal.option_type)

    def test_s3_generates_natural_entry_hold_and_convergence_exit_from_temporal_zscore(self):
        from datetime import datetime

        strategy = Track3StatisticalArbitrage(
            enabled=True, capital_gate_min=1.0, risk_limits_available=True,
            base_round_trip_cost=10000.0,
        )
        registry = StrategyRegistry()
        registry.register(strategy)
        hub = StrategyHub(registry, ((strategy.strategy_id, "1.0"),))
        results = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S3"]:
            observed = datetime.fromisoformat(row["event_time"])
            z_score = row["market"]["spread_z"]
            current_pnl = max(0.0, (2.2 - z_score) * 10.0 * 0.8 * 250000.0) if row["event_index"] >= 4 else 0.0
            values = {
                "spread.z_score": z_score,
                "spread.std": 10.0,
                "volatility.ratio": 1.0,
                "microstructure.spread": 0.1,
                "price.change_rate": 0.0,
                "market.gap_pct": 0.0,
                "cost.fees": 0.0,
                "portfolio.current_pnl": current_pnl,
                "portfolio.options_pnl": 0.0,
                "portfolio.premium_spent": 100000.0,
                "market.current_regime": "NORMAL",
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S3", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            payload = Track3MarketInput(
                spread_history=(0.5, 1.2, z_score), active_vol=1.0, base_vol=1.0,
                time_str=observed.strftime("%H:%M:%S"), current_price=row["market"]["underlying_price"],
                contract_multiplier=250000.0, regime="NORMAL", date_str=observed.strftime("%Y%m%d"),
                spread_identity_verified=True, futures_identity_verified=True, cost_model_verified=True,
            )
            context = StrategyContext(
                strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
            )
            result = hub.run({strategy.strategy_id: context})
            self.assertFalse(result.failures)
            results[row["event_id"]] = tuple(result.signals)
        self.assertEqual((), results["S3-T1"])
        self.assertEqual((), results["S3-T2"])
        self.assertEqual(1, len(results["S3-T3"]))
        self.assertIn("EXECUTE_STAT_ARB", results["S3-T3"][0].reason)
        self.assertEqual((), results["S3-T4"])
        self.assertEqual((), results["S3-T5"])
        self.assertEqual(1, len(results["S3-T6"]))
        self.assertIn("CLOSE_STAT_ARB", results["S3-T6"][0].reason)

    def test_s2_generates_natural_entry_from_temporal_quote_volume_and_analytics(self):
        from datetime import datetime

        strategy = Track2AsymmetricTrap(runtime_config_verified=True, risk_limits_available=True)
        registry = StrategyRegistry()
        registry.register(strategy)
        hub = StrategyHub(registry, ((strategy.strategy_id, strategy.version),))
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S2"]:
            observed = datetime.fromisoformat(row["event_time"])
            market = row["market"]
            values = {
                "volatility.bbw": market["bbw_ready"],
                "volume.z_score": market["volume_zscore"],
                "microstructure.obi": market["orderbook_imbalance"],
                "futures.basis": market["futures_basis"],
                "options.put_iv": market["iv_put"],
                "options.call_iv": market["iv_call"],
                "volume_profile.poc": market["poc_price"],
                "volatility.active": market["active_vol_ratio"],
                "volatility.base": 1.0,
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S2", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            tick = CanonicalMarketTick(
                instrument_id="KOSPI200_ASSUMED_SYNTHETIC", observed_at=observed,
                price=__import__("decimal").Decimal(str(market["underlying_price"])),
            )
            context = StrategyContext(
                market_state=MarketState(as_of=observed, ticks={tick.instrument_id: tick}, quality={}),
                strategy_id=strategy.strategy_id, analytics=analytics,
            )
            result = hub.run({strategy.strategy_id: context})
            self.assertFalse(result.failures)
            signals_by_event[row["event_id"]] = tuple(result.signals)
            if row["event_index"] == 3:
                strategy.on_execution_result(
                    "ASYMMETRIC_TRAP_NARROW",
                    SimpleNamespace(group_complete=True, position_flat=False),
                )
        self.assertEqual((), signals_by_event["S2-T1"])
        self.assertEqual((), signals_by_event["S2-T2"])
        self.assertEqual(1, len(signals_by_event["S2-T3"]))
        self.assertEqual("ASYMMETRIC_TRAP_ENTRY", signals_by_event["S2-T3"][0].reason)
        self.assertTrue(strategy._trap_active)
        self.assertEqual((), signals_by_event["S2-T4"])
        self.assertEqual((), signals_by_event["S2-T5"])
        self.assertEqual((), signals_by_event["S2-T6"])
        self.assertEqual("GROUP_PNL_SNAPSHOT_UNAVAILABLE", strategy._group_pnl_status)

    def test_s4_isolated_natural_basecamp_hedge_and_trailing_exit_from_temporal_inputs(self):
        from datetime import datetime
        from decimal import Decimal

        strategy = Track4GammaScalping(
            enabled=True, capital_gate_min=Decimal("1"), risk_limits_available=True,
        )
        registry = StrategyRegistry()
        registry.register(strategy)
        hub = StrategyHub(registry, ((strategy.strategy_id, strategy.version),))
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S4"]:
            observed = datetime.fromisoformat(row["event_time"])
            market = row["market"]
            actual_hedge_qty = -1 if row["event_index"] >= 4 else 0
            data = Track4MarketInput(
                observed_at=observed,
                current_price=Decimal(str(market["underlying_price"])),
                active_vol=Decimal(str(market["active_vol_ratio"])),
                base_vol=Decimal("1"),
                time_str=observed.strftime("%H:%M:%S"),
                current_delta=Decimal(str(market["delta"])),
                current_gamma=Decimal("0.02"),
                current_pnl=Decimal(str(market["portfolio_pnl"])),
                current_equity=Decimal("100000"),
                price_history=tuple(Decimal(str(x)) for x in (99.8, 100.0, market["underlying_price"])),
                premium_spent=Decimal(str(market["premium_spent"])),
                max_hedge_qty=1,
                actual_hedge_qty=actual_hedge_qty,
                pending_hedge_qty=0,
                owned_option_quantity=1,
            )
            values = {
                "volatility.active": market["active_vol_ratio"],
                "volatility.base": 1.0,
                "volatility.ratio": market["active_vol_ratio"],
                "options.delta": market["delta"],
                "portfolio.current_pnl": market["portfolio_pnl"],
                "portfolio.premium_spent": market["premium_spent"],
                "portfolio.equity": 100000.0,
                "price.tick_deadband": 0.05,
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S4_ISOLATED", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            context = StrategyContext(
                strategy_id=strategy.strategy_id, input=StrategyInput(payload=data), analytics=analytics,
            )
            result = hub.run({strategy.strategy_id: context})
            self.assertFalse(result.failures)
            signals_by_event[row["event_id"]] = tuple(result.signals)
        self.assertEqual((), signals_by_event["S4-T1"])
        self.assertEqual((), signals_by_event["S4-T2"])
        self.assertGreaterEqual(len(signals_by_event["S4-T3"]), 1)
        self.assertTrue(any(str(signal.kind) == "NON_EXECUTION" for signal in signals_by_event["S4-T3"]))
        self.assertTrue(any(signal.execution_proposal is not None and signal.execution_proposal.tag_id == "GAMMA_REBALANCE" for signal in signals_by_event["S4-T3"]))
        self.assertEqual((), signals_by_event["S4-T4"])
        self.assertEqual(1, len(signals_by_event["S4-T5"]))
        self.assertEqual("PROFIT_TAKEN_TRAILING_STOP", signals_by_event["S4-T5"][0].execution_proposal.tag_id)
        self.assertEqual((), signals_by_event["S4-T6"])

    def test_s6_generates_natural_daily_entry_and_per_leg_trailing_exit(self):
        from datetime import datetime
        from decimal import Decimal

        strategy = Track6DailyTailInsurance(runtime_config_verified=True, risk_limits_available=True)
        registry = StrategyRegistry()
        registry.register(strategy)
        hub = StrategyHub(registry, ((strategy.strategy_id, strategy.version),))
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S6"]:
            observed = datetime.fromisoformat(row["event_time"])
            market = row["market"]
            marks = (
                Track6OptionMark("S6-PUT-SYN", "PUT", Decimal("490"), "20261105",
                    Decimal(str(market["s6_put_bid"])), Decimal(str(market["s6_put_ask"])),
                    Decimal(str(market["s6_put_bid"])), observed, "ASSUMED_SYNTHETIC", "a" * 64),
                Track6OptionMark("S6-CALL-SYN", "CALL", Decimal("510"), "20261105",
                    Decimal(str(market["s6_call_bid"])), Decimal(str(market["s6_call_ask"])),
                    Decimal(str(market["s6_call_bid"])), observed, "ASSUMED_SYNTHETIC", "b" * 64),
            )
            payload = Track6ExecutionInput(
                strategy_id=strategy.strategy_id, date_str=observed.strftime("%Y%m%d"),
                time_str=observed.strftime("%H:%M:%S"), listed_put_strike=Decimal("490"),
                listed_call_strike=Decimal("510"), contract_multiplier=Decimal("250000"),
                listed_put_instrument_id="S6-PUT-SYN", listed_call_instrument_id="S6-CALL-SYN",
                expiry="20261105", option_marks=marks,
            )
            values = {
                "price.last": Decimal(str(market["underlying_price"])),
                "volatility.active": Decimal(str(market["active_vol_ratio"])),
                "volatility.base": Decimal("1"),
                "volatility.ratio": Decimal(str(market["active_vol_ratio"])),
                "portfolio.premium_spent": Decimal("500000"),
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S6", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            context = StrategyContext(
                strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
            )
            result = hub.run({strategy.strategy_id: context})
            self.assertFalse(result.failures)
            signals_by_event[row["event_id"]] = tuple(result.signals)
            if row["event_index"] == 3:
                from types import SimpleNamespace
                reports = tuple(
                    SimpleNamespace(leg_id=leg, status="FILLED", filled_quantity=1, remaining_quantity=0,
                        execution_id=f"S6-{leg}-FILL", execution_timestamp=observed,
                        execution_price=Decimal("1.0"))
                    for leg in ("put", "call")
                )
                strategy.on_execution_result(
                    "DAILY_TAIL_INSURANCE_ENTRY",
                    SimpleNamespace(reports=reports, group_complete=True, position_flat=False),
                )
        self.assertEqual((), signals_by_event["S6-T1"])
        self.assertEqual((), signals_by_event["S6-T2"])
        self.assertEqual(1, len(signals_by_event["S6-T3"]))
        self.assertEqual("DAILY_TAIL_INSURANCE_ENTRY", signals_by_event["S6-T3"][0].execution_proposal.tag_id)
        self.assertEqual((), signals_by_event["S6-T4"])
        self.assertEqual(1, len(signals_by_event["S6-T5"]))
        self.assertEqual("DAILY_TAIL_INSURANCE_TRAILING_CLOSE_PUT", signals_by_event["S6-T5"][0].execution_proposal.tag_id)
        self.assertEqual((), signals_by_event["S6-T6"])

    def test_s8_generates_natural_monthly_entry_and_per_leg_mark_exit(self):
        from datetime import datetime
        from decimal import Decimal
        from types import SimpleNamespace

        strategy = Track8MacroRegimeMonthlyStrangle(runtime_config_verified=True, risk_limits_available=True)
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S8"]:
            observed = datetime.fromisoformat(row["event_time"])
            market = row["market"]
            values = {
                "options.dte": Decimal(str(market["s8_dte"])),
                "market.current_regime": "NORMAL",
                "options.call_strike": Decimal("515"),
                "options.put_strike": Decimal("485"),
                "options.call_contract_multiplier": Decimal("250000"),
                "options.put_contract_multiplier": Decimal("250000"),
                "options.expiry_date": "20261119",
                "options.track8_call_mark_price": Decimal(str(market["s8_call_mark"])),
                "options.track8_put_mark_price": Decimal(str(market["s8_put_mark"])),
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S8", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            common = SimpleNamespace(budget=None, date_str=observed.strftime("%Y%m%d"), as_of=observed)
            context = SimpleNamespace(
                strategy_id=strategy.strategy_id, analytics=analytics,
                input=SimpleNamespace(common=common),
            )
            signals = tuple(strategy.evaluate(context))
            signals_by_event[row["event_id"]] = signals
            if row["event_index"] == 1:
                self.assertEqual(1, len(signals))
                plan = strategy.build_execution_plan("A23-S8-GROUP", proposal=signals[0].execution_proposal)
                self.assertEqual("MONTHLY_STRANGLE_ENTRY_CALL", plan.purpose)
                report = SimpleNamespace(
                    leg_id="call", status="FILLED", filled_quantity=1, remaining_quantity=0,
                    execution_id="A23-S8-CALL-FILL", execution_timestamp=observed,
                    execution_price=Decimal("1.0"),
                )
                strategy.on_execution_result(
                    "MONTHLY_STRANGLE_ENTRY_CALL",
                    SimpleNamespace(group_id="A23-S8-GROUP", reports=(report,), group_complete=True),
                )
            elif row["event_index"] == 2:
                self.assertEqual(1, len(signals))
                plan = strategy.build_execution_plan("A23-S8-PUT-SIGNAL", proposal=signals[0].execution_proposal)
                self.assertEqual("MONTHLY_STRANGLE_ENTRY_PUT", plan.purpose)
                report = SimpleNamespace(
                    leg_id="put", status="FILLED", filled_quantity=1, remaining_quantity=0,
                    execution_id="A23-S8-PUT-FILL", execution_timestamp=observed,
                    execution_price=Decimal("1.0"),
                )
                strategy.on_execution_result(
                    "MONTHLY_STRANGLE_ENTRY_PUT",
                    SimpleNamespace(group_id="A23-S8-GROUP", reports=(report,), group_complete=True),
                )
        self.assertEqual(1, len(signals_by_event["S8-T1"]))
        self.assertEqual("MONTHLY_STRANGLE_ENTRY_CALL", signals_by_event["S8-T1"][0].execution_proposal.tag_id)
        self.assertEqual(1, len(signals_by_event["S8-T2"]))
        self.assertEqual("MONTHLY_STRANGLE_ENTRY_PUT", signals_by_event["S8-T2"][0].execution_proposal.tag_id)
        self.assertEqual((), signals_by_event["S8-T3"])
        self.assertEqual(1, len(signals_by_event["S8-T4"]))
        self.assertEqual("MONTHLY_STRANGLE_CLOSE_CALL", signals_by_event["S8-T4"][0].execution_proposal.tag_id)

    def test_s7_generates_natural_weekly_put_call_entry_and_per_leg_stop(self):
        from datetime import datetime
        from decimal import Decimal
        from types import SimpleNamespace

        strategy = Track7VolatilitySkewWeeklyInsurance(runtime_config_verified=True, risk_limits_available=True)
        signals_by_event = {}
        for row in [r for r in self.rows if r["strategy_name"] == "S7"]:
            observed = datetime.fromisoformat(row["event_time"])
            market = row["market"]
            payload = Track7ExecutionInput(
                strategy_id=strategy.strategy_id, expiry="20261105",
                reference_price=Decimal("100"), put_strike=Decimal("90"),
                call_strike=Decimal("110"), contract_multiplier=Decimal("250000"),
            )
            values = {
                "price.last": Decimal(str(market["underlying_price"])),
                "calendar.is_new_week_start": market["is_new_week_start"],
                "calendar.is_expiry_day": market["is_expiry_day"],
                "volatility.active": Decimal(str(market["active_vol_ratio"])),
                "volatility.base": Decimal("1"),
                "options.track7_put_mark_price": Decimal(str(market["s7_put_mark"])),
                "options.track7_call_mark_price": Decimal(str(market["s7_call_mark"])),
            }
            metrics = {
                key: AnalyticsMetric(
                    metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                    unit="ASSUMED_SYNTHETIC", as_of=observed,
                    calculation_version="A23_STAGE8_SYNTHETIC_V1",
                    provenance=("ASSUMED_SYNTHETIC",),
                )
                for key, value in values.items()
            }
            analytics = AnalyticsSnapshot(
                run_id="A23_STAGE8_S7", instrument_identity=None, as_of=observed,
                timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
                metrics=metrics,
            )
            context = StrategyContext(
                strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
            )
            signals = tuple(strategy.evaluate(context))
            signals_by_event[row["event_id"]] = signals
            if row["event_index"] == 3:
                self.assertEqual(1, len(signals))
                put_plan = strategy.build_execution_plan("A23-S7-GROUP", proposal=signals[0].execution_proposal)
                report = SimpleNamespace(
                    leg_id="put", status="FILLED", filled_quantity=1, remaining_quantity=0,
                    execution_id="A23-S7-PUT-FILL", execution_timestamp=observed,
                    execution_price=Decimal("1.0"),
                )
                strategy.on_execution_result(
                    put_plan.purpose,
                    SimpleNamespace(group_id=put_plan.group_id, reports=(report,), group_complete=True, position_flat=False),
                )
            elif row["event_index"] == 4:
                self.assertEqual(1, len(signals))
                call_plan = strategy.build_execution_plan("A23-S7-CALL-GROUP-IGNORED", proposal=signals[0].execution_proposal)
                report = SimpleNamespace(
                    leg_id="call", status="FILLED", filled_quantity=1, remaining_quantity=0,
                    execution_id="A23-S7-CALL-FILL", execution_timestamp=observed,
                    execution_price=Decimal("1.0"),
                )
                strategy.on_execution_result(
                    call_plan.purpose,
                    SimpleNamespace(group_id=call_plan.group_id, reports=(report,), group_complete=True, position_flat=False),
                )
        self.assertEqual((), signals_by_event["S7-T1"])
        self.assertEqual((), signals_by_event["S7-T2"])
        self.assertEqual(1, len(signals_by_event["S7-T3"]))
        self.assertEqual("WEEKLY_INSURANCE_ENTRY_PUT", signals_by_event["S7-T3"][0].execution_proposal.tag_id)
        self.assertEqual(1, len(signals_by_event["S7-T4"]))
        self.assertEqual("WEEKLY_INSURANCE_ENTRY_CALL", signals_by_event["S7-T4"][0].execution_proposal.tag_id)
        self.assertEqual(1, len(signals_by_event["S7-T5"]))
        self.assertEqual("WEEKLY_INSURANCE_CLOSE_PUT", signals_by_event["S7-T5"][0].execution_proposal.tag_id)

    def test_s5_remains_fail_closed_when_temporal_gap_conditions_arrive_under_policy_conflict(self):
        from datetime import datetime
        from decimal import Decimal
        from pathlib import Path

        policy_path = ROOT / "config" / "validation_only" / "A14_S4_S5_QUANT_POLICY_BASELINE_20261207.json"
        policy = json.loads(policy_path.read_text(encoding="utf-8-sig"))
        self.assertEqual("APPROVED_FOR_SYNTHETIC_VALIDATION_ONLY", policy["s5"]["policy_state"])
        strategy = Track5GapDivergence(runtime_config_verified=True, risk_limits_available=True)
        self.assertFalse(strategy.CURRENT_EXECUTION_POLICY_APPROVED)
        row = next(r for r in self.rows if r["strategy_name"] == "S5" and r["event_index"] == 3)
        observed = datetime.fromisoformat(row["event_time"])
        values = {
            "price.open": Decimal("101.2"),
            "price.gap": Decimal(str(row["market"]["gap_points"])),
            "price.last": Decimal(str(row["market"]["underlying_price"])),
            "price.previous_close": Decimal("100"),
            "volatility.expected_move": Decimal("1.5"),
            "stats.z_score": Decimal("2.0"),
            "regime.market": "NORMAL",
        }
        metrics = {
            key: AnalyticsMetric(
                metric_key=key, value=value, status=AnalyticsStatus.AVAILABLE,
                unit="ASSUMED_SYNTHETIC", as_of=observed,
                calculation_version="A23_STAGE8_SYNTHETIC_V1",
                provenance=("ASSUMED_SYNTHETIC",),
            )
            for key, value in values.items()
        }
        analytics = AnalyticsSnapshot(
            run_id="A23_STAGE8_S5_BLOCKED", instrument_identity=None, as_of=observed,
            timeframe="tick", window=1, analytics_version="A23_STAGE8_SYNTHETIC_V1",
            metrics=metrics,
        )
        payload = Track5ExecutionInput(
            expiry="20261105", atm_strike=Decimal("100"), selected_strike=Decimal("110"),
            option_type="CALL", strike_rank=2, liquidity_score=Decimal("1"),
        )
        context = StrategyContext(
            strategy_id=strategy.strategy_id, input=StrategyInput(payload=payload), analytics=analytics,
        )
        self.assertEqual((), tuple(strategy.evaluate(context)))
        self.assertEqual("TRACK5_CURRENT_EXECUTION_POLICY_UNAPPROVED", strategy.last_block_reason)


if __name__ == "__main__":
    unittest.main()
