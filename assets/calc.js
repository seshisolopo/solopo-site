/* Solopo calculation logic. Pure functions, no DOM. Tax-year constants are in one place. */
(function (root) {
  var TAX = {
    year: 2026,
    stdDeduction: 16100,          // single filer (IRS, 2026)
    ssWageBase: 184500,           // verify against SSA before relying on it
    brackets: [                   // single filer, [upper bound, rate]
      [12400, 0.10], [50400, 0.12], [105700, 0.22], [201775, 0.24],
      [256225, 0.32], [640600, 0.35], [Infinity, 0.37]
    ]
  };

  function incomeTax(taxable) {
    var tax = 0, lower = 0;
    for (var i = 0; i < TAX.brackets.length; i++) {
      var cap = TAX.brackets[i][0], rate = TAX.brackets[i][1];
      if (taxable > lower) tax += (Math.min(taxable, cap) - lower) * rate;
      lower = cap;
    }
    return tax;
  }

  // Federal-only estimate for a single filer with self-employment income.
  function selfEmploymentTax(netProfit) {
    var base = Math.max(0, netProfit) * 0.9235;
    var ss = Math.min(base, TAX.ssWageBase) * 0.124;
    var medicare = base * 0.029;
    return ss + medicare;
  }

  function estimateTax(netProfit) {
    netProfit = Math.max(0, netProfit || 0);
    var se = selfEmploymentTax(netProfit);
    var taxable = Math.max(0, netProfit - se / 2 - TAX.stdDeduction);
    var inc = incomeTax(taxable);
    var total = se + inc;
    return {
      selfEmploymentTax: se, incomeTax: inc, total: total,
      quarterly: total / 4,
      effectiveRate: netProfit ? total / netProfit : 0,
      setAsidePct: netProfit ? total / netProfit : 0
    };
  }

  // Rate needed to hit a take-home target after tax, costs and non-billable time.
  function hourlyRate(o) {
    var takeHome = o.takeHome, costs = o.costs, taxPct = o.taxPct / 100;
    var hoursPerWeek = o.hoursPerWeek, weeksOff = o.weeksOff, billablePct = o.billablePct / 100;
    var weeks = Math.max(1, 52 - weeksOff);
    var billableHours = weeks * hoursPerWeek * billablePct;
    var revenue = (takeHome / (1 - taxPct)) + costs;
    return { revenue: revenue, billableHours: billableHours, rate: billableHours ? revenue / billableHours : 0 };
  }

  // Fixed project price from estimated hours, with scope-creep buffer.
  function projectPrice(o) {
    var hours = o.hours * (1 + o.bufferPct / 100);
    var base = hours * o.rate;
    var price = base + o.expenses;
    return { hours: hours, base: base, price: price, effectiveRate: o.hours ? price / o.hours : 0 };
  }

  var api = { TAX: TAX, incomeTax: incomeTax, selfEmploymentTax: selfEmploymentTax,
              estimateTax: estimateTax, hourlyRate: hourlyRate, projectPrice: projectPrice };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.Solopo = api;
})(this);
