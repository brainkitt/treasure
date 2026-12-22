// EchoBot - London-open breakout on XAUUSD for cTrader Automate.
//
// Rule (all clock times are Europe/London local time, DST handled by the time zone):
//   1. Range = high/low of the M15 bars that START in [00:00, 07:00).
//   2. Between 07:00 and 10:00 the FIRST M15 bar that CLOSES outside the range -> market order in that
//      direction at the next bar open. One trade per day.
//   3. Fixed stop-loss (price distance, default 10.00), no take-profit, flat at 16:00 London.
//   4. Volume = the symbol's minimum (default).
//
// Attach to an XAUUSD chart (any timeframe: the bot reads M15 bars itself).
using System;
using cAlgo.API;
using cAlgo.API.Internals;

namespace cAlgo.Robots
{
    [Robot(TimeZone = TimeZones.UTC, AccessRights = AccessRights.None)]
    public class EchoBot : Robot
    {
        [Parameter("Stop distance (price)", DefaultValue = 10.0, MinValue = 0.5)]
        public double StopDistance { get; set; }

        [Parameter("Volume in units (0 = minimum)", DefaultValue = 0, MinValue = 0)]
        public double VolumeUnits { get; set; }

        [Parameter("Range start (London hour)", DefaultValue = 0.0)]
        public double RangeStartHour { get; set; }

        [Parameter("Range end / first entry (London hour)", DefaultValue = 7.0)]
        public double RangeEndHour { get; set; }

        [Parameter("Last entry (London hour)", DefaultValue = 10.0)]
        public double EntryEndHour { get; set; }

        [Parameter("Time exit (London hour)", DefaultValue = 16.0)]
        public double ExitHour { get; set; }

        [Parameter("Max spread (price)", DefaultValue = 0.60)]
        public double MaxSpread { get; set; }

        [Parameter("Equity stop (0 = off)", DefaultValue = 40.0)]
        public double EquityStop { get; set; }

        private const string Label = "ECHO";
        private Bars _m15;
        private TimeZoneInfo _london;
        private DateTime _doneDay = DateTime.MinValue;

        protected override void OnStart()
        {
            try { _london = TimeZoneInfo.FindSystemTimeZoneById("Europe/London"); }
            catch (Exception) { _london = TimeZoneInfo.FindSystemTimeZoneById("GMT Standard Time"); }
            _m15 = MarketData.GetBars(TimeFrame.Minute15);
            _m15.BarOpened += OnM15Bar;
        }

        private DateTime ToLondon(DateTime utc)
        {
            return TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(utc, DateTimeKind.Utc), _london);
        }

        private static double HourOf(DateTime t)
        {
            return t.Hour + t.Minute / 60.0;
        }

        private Position Current()
        {
            return Positions.Find(Label, SymbolName);
        }

        protected override void OnTick()
        {
            var pos = Current();
            if (pos == null)
                return;
            var now = ToLondon(Server.Time);
            if (HourOf(now) >= ExitHour || now.Date != ToLondon(pos.EntryTime).Date)
                ClosePosition(pos);
        }

        private void OnM15Bar(BarOpenedEventArgs args)
        {
            if (Current() != null)
                return;
            int last = _m15.Count - 2;                       // the bar that has just closed
            if (last < 40)
                return;
            var sig = ToLondon(_m15.OpenTimes[last]);
            double sigHour = HourOf(sig);
            if (sig.Date == _doneDay || sigHour < RangeEndHour || sigHour >= EntryEndHour)
                return;

            double hi = double.MinValue, lo = double.MaxValue;
            int n = 0;
            for (int i = last - 1; i >= 0 && i > last - 200; i--)
            {
                var l = ToLondon(_m15.OpenTimes[i]);
                if (l.Date != sig.Date)
                    break;
                double h = HourOf(l);
                if (h >= RangeStartHour && h < RangeEndHour)
                {
                    hi = Math.Max(hi, _m15.HighPrices[i]);
                    lo = Math.Min(lo, _m15.LowPrices[i]);
                    n++;
                }
            }
            if (n < (RangeEndHour - RangeStartHour) * 4.0 * 0.7)     // needs >= 70% of the range bars
                return;

            double c = _m15.ClosePrices[last];
            int side = c > hi ? 1 : (c < lo ? -1 : 0);
            if (side == 0)
                return;

            _doneDay = sig.Date;                             // first break only: one decision per day
            if (EquityStop > 0 && Account.Equity < EquityStop)
            {
                Print("Equity below the equity stop, no new trades.");
                return;
            }
            if (Symbol.Spread > MaxSpread)
            {
                Print("Spread too wide, entry skipped.");
                return;
            }
            double volume = VolumeUnits > 0 ? Symbol.NormalizeVolumeInUnits(VolumeUnits, RoundingMode.Down) : Symbol.VolumeInUnitsMin;
            double slPips = StopDistance / Symbol.PipSize;
            ExecuteMarketOrder(side > 0 ? TradeType.Buy : TradeType.Sell, SymbolName, volume, Label, slPips, null);
        }
    }
}
