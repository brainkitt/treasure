//+------------------------------------------------------------------+
//| EchoGoldLondon.mq5 - London-open breakout on XAUUSD (M15)        |
//|                                                                  |
//| Rule (all clock times are Europe/London local time):             |
//|  1. Range = high/low of the M15 bars that START in [00:00,07:00)  |
//|  2. Between 07:00 and 10:00 the FIRST M15 bar that CLOSES outside |
//|     the range -> market order in that direction at the next bar. |
//|     One trade per day.                                           |
//|  3. Fixed stop-loss (price distance, default 10.00), no take-    |
//|     profit, position closed at 16:00 London. Never held overnight|
//|  4. Volume = the symbol's minimum lot (default).                 |
//|                                                                  |
//| Attach to an XAUUSD M15 chart. Set InpServerUtcOffset to your    |
//| broker's server-time offset from UTC in WINTER and InpServerDst  |
//| to the DST rule the server follows (most "GMT+2/+3" brokers: US).|
//+------------------------------------------------------------------+
#property copyright "ECHO"
#property version   "1.00"

#include <Trade/Trade.mqh>

enum ENUM_SERVER_DST { DST_NONE = 0, DST_US = 1, DST_EU = 2 };

input double          InpStopDistance    = 10.0;   // Stop-loss distance in price (10.0 = $10 per oz)
input double          InpLots            = 0.0;    // Lots (0 = symbol minimum)
input double          InpRangeStartHour  = 0.0;    // Range start, London hour
input double          InpRangeEndHour    = 7.0;    // Range end / first entry, London hour
input double          InpEntryEndHour    = 10.0;   // Last entry, London hour
input double          InpExitHour        = 16.0;   // Time exit, London hour
input double          InpMaxSpread       = 0.60;   // Skip the entry if spread (price) is wider than this
input int             InpServerUtcOffset = 0;      // Server time minus UTC in winter, hours (Deriv: 0, many brokers: 2)
input ENUM_SERVER_DST InpServerDst       = DST_NONE; // DST rule the SERVER clock follows
input double          InpEquityStop      = 40.0;   // Stop opening trades when equity falls below this (0 = off)
input long            InpMagic           = 20261222;

CTrade   trade;
datetime g_lastBar   = 0;
int      g_doneDay   = -1;     // London day-of-year already traded / skipped

//--- day of month of the n-th (n>0) or last (n=0) Sunday of a month
int NthSunday(const int year, const int month, const int n)
  {
   MqlDateTime d; ZeroMemory(d); d.year = year; d.mon = month; d.day = 1; d.hour = 0; d.min = 0; d.sec = 0;
   datetime first = StructToTime(d);
   TimeToStruct(first, d);
   int firstSunday = 1 + ((7 - d.day_of_week) % 7);
   if(n > 0) return firstSunday + 7 * (n - 1);
   int days = 31;
   if(month == 4 || month == 6 || month == 9 || month == 11) days = 30;
   int last = firstSunday;
   while(last + 7 <= days) last += 7;
   return last;
  }

//--- is `utc` inside EU summer time (last Sun Mar 01:00 UTC .. last Sun Oct 01:00 UTC)
bool IsEuDst(const datetime utc)
  {
   MqlDateTime d; TimeToStruct(utc, d);
   MqlDateTime a; ZeroMemory(a); a.year = d.year; a.mon = 3;  a.day = NthSunday(d.year, 3, 0);  a.hour = 1; a.min = 0; a.sec = 0;
   MqlDateTime b; ZeroMemory(b); b.year = d.year; b.mon = 10; b.day = NthSunday(d.year, 10, 0); b.hour = 1; b.min = 0; b.sec = 0;
   return (utc >= StructToTime(a) && utc < StructToTime(b));
  }

//--- is `t` (approximately UTC) inside US daylight time (2nd Sun Mar .. 1st Sun Nov, switch ~07:00 UTC)
bool IsUsDst(const datetime t)
  {
   MqlDateTime d; TimeToStruct(t, d);
   MqlDateTime a; ZeroMemory(a); a.year = d.year; a.mon = 3;  a.day = NthSunday(d.year, 3, 2);  a.hour = 7; a.min = 0; a.sec = 0;
   MqlDateTime b; ZeroMemory(b); b.year = d.year; b.mon = 11; b.day = NthSunday(d.year, 11, 1); b.hour = 6; b.min = 0; b.sec = 0;
   return (t >= StructToTime(a) && t < StructToTime(b));
  }

//--- server time -> UTC
datetime ServerToUtc(const datetime server)
  {
   datetime utc = server - InpServerUtcOffset * 3600;
   if(InpServerDst == DST_US && IsUsDst(utc)) utc -= 3600;
   if(InpServerDst == DST_EU && IsEuDst(utc)) utc -= 3600;
   return utc;
  }

//--- server time -> London local time
datetime ServerToLondon(const datetime server)
  {
   datetime utc = ServerToUtc(server);
   return IsEuDst(utc) ? utc + 3600 : utc;
  }

double HourOf(const datetime t)
  {
   MqlDateTime d; TimeToStruct(t, d);
   return d.hour + d.min / 60.0;
  }

int DayKey(const datetime t)
  {
   MqlDateTime d; TimeToStruct(t, d);
   return d.year * 1000 + d.day_of_year;
  }

bool FindPosition(ulong &ticket)
  {
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong tk = PositionGetTicket(i);
      if(tk == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) == _Symbol && PositionGetInteger(POSITION_MAGIC) == InpMagic)
        { ticket = tk; return true; }
     }
   return false;
  }

double NormalizeLots(double lots)
  {
   double vmin  = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double vstep = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   if(lots <= 0.0) return vmin;
   lots = MathMax(vmin, MathFloor(lots / vstep + 1e-9) * vstep);
   return NormalizeDouble(lots, 2);
  }

int OnInit()
  {
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(50);
   long fill = SymbolInfoInteger(_Symbol, SYMBOL_FILLING_MODE);
   if((fill & SYMBOL_FILLING_FOK) != 0)      trade.SetTypeFilling(ORDER_FILLING_FOK);
   else if((fill & SYMBOL_FILLING_IOC) != 0) trade.SetTypeFilling(ORDER_FILLING_IOC);
   else                                      trade.SetTypeFilling(ORDER_FILLING_RETURN);
   if(_Period != PERIOD_M15)
      Print("EchoGoldLondon: attach to an M15 chart (signals are always computed on M15 bars).");
   return INIT_SUCCEEDED;
  }

void OnTick()
  {
   //--- 1) time exit, checked on every tick
   ulong ticket;
   bool  havePos = FindPosition(ticket);
   if(havePos)
     {
      datetime ldn = ServerToLondon(TimeCurrent());
      datetime opened = ServerToLondon((datetime)PositionGetInteger(POSITION_TIME));
      if(HourOf(ldn) >= InpExitHour || DayKey(ldn) != DayKey(opened))
         trade.PositionClose(ticket);
     }

   //--- 2) signals once per completed M15 bar
   datetime barTime = iTime(_Symbol, PERIOD_M15, 0);
   if(barTime == g_lastBar) return;
   g_lastBar = barTime;
   if(havePos) return;

   datetime sigOpen = iTime(_Symbol, PERIOD_M15, 1);          // the bar that has just closed
   datetime sigLdn  = ServerToLondon(sigOpen);
   double   sigHour = HourOf(sigLdn);
   int      day     = DayKey(sigLdn);
   if(day == g_doneDay) return;
   if(sigHour < InpRangeEndHour || sigHour >= InpEntryEndHour) return;

   //--- range of today's London session [start, end)
   double hi = -DBL_MAX, lo = DBL_MAX;
   int    n  = 0;
   for(int i = 2; i < 200; i++)
     {
      datetime t = iTime(_Symbol, PERIOD_M15, i);
      if(t == 0) break;
      datetime l = ServerToLondon(t);
      if(DayKey(l) != day) break;
      double h = HourOf(l);
      if(h >= InpRangeStartHour && h < InpRangeEndHour)
        {
         hi = MathMax(hi, iHigh(_Symbol, PERIOD_M15, i));
         lo = MathMin(lo, iLow(_Symbol, PERIOD_M15, i));
         n++;
        }
     }
   if(n < (InpRangeEndHour - InpRangeStartHour) * 4.0 * 0.7) return;   // needs >= 70% of the range bars

   double c = iClose(_Symbol, PERIOD_M15, 1);
   int side = 0;
   if(c > hi) side = 1;
   else if(c < lo) side = -1;
   if(side == 0) return;

   g_doneDay = day;                                           // first break only: one decision per day
   if(InpEquityStop > 0.0 && AccountInfoDouble(ACCOUNT_EQUITY) < InpEquityStop)
     { Print("EchoGoldLondon: equity below the equity stop, no new trades."); return; }

   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   if(ask - bid > InpMaxSpread)
     { Print("EchoGoldLondon: spread too wide, entry skipped."); return; }

   double lots = NormalizeLots(InpLots);
   int    dg   = (int)SymbolInfoInteger(_Symbol, SYMBOL_DIGITS);
   if(side > 0)
      trade.Buy(lots, _Symbol, 0.0, NormalizeDouble(ask - InpStopDistance, dg), 0.0, "ECHO London breakout");
   else
      trade.Sell(lots, _Symbol, 0.0, NormalizeDouble(bid + InpStopDistance, dg), 0.0, "ECHO London breakout");
  }
//+------------------------------------------------------------------+
