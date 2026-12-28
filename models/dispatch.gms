* Illustrative standalone LP/MILP stub. Run from repository root:
* gams models/dispatch.gms --mode=lp   (or --mode=milp)
* Stub inputs below are NOT the Python CSV case; replace with verified data.
* Hydrogen LHV 33.3 and HHV 39.4 kWh/kg; sec is electrical kWh/kg,
* not an efficiency. Do not mix LHV and HHV when reporting efficiency.
$if not set mode $set mode lp
Set t hours /h1*h24/;
Parameters demand_kg(t), renewable_kwh(t), grid_price_eur_per_kwh(t);
demand_kg(t) = 10;
renewable_kwh(t) = 250$(ord(t) >= 9 and ord(t) <= 16);
grid_price_eur_per_kwh(t) = 0.15;
Scalars specific_energy_kwh_per_kg /50/, production_capacity_kg /30/,
        storage_capacity_kg /150/, initial_storage_kg /100/,
        production_cost_eur_per_kg /0.30/, minimum_on_kg /5/;
Positive Variables production_kg(t), grid_kwh(t), renewable_used_kwh(t), storage_kg(t);
Binary Variable on(t);
Variable total_cost;
Equations objective, energy_balance(t), hydrogen_balance(t), terminal(t),
          on_upper(t), on_lower(t);
objective.. total_cost =e= sum(t, grid_price_eur_per_kwh(t)*grid_kwh(t)
                               + production_cost_eur_per_kg*production_kg(t));
energy_balance(t).. grid_kwh(t) + renewable_used_kwh(t)
                       =e= specific_energy_kwh_per_kg*production_kg(t);
hydrogen_balance(t).. storage_kg(t) =e= storage_kg(t-1)
    + initial_storage_kg$(ord(t)=1) + production_kg(t) - demand_kg(t);
terminal(t)$(ord(t)=card(t)).. storage_kg(t) =e= initial_storage_kg;
on_upper(t).. production_kg(t) =l= production_capacity_kg*on(t);
on_lower(t).. production_kg(t) =g= minimum_on_kg*on(t);
production_kg.up(t) = production_capacity_kg;
renewable_used_kwh.up(t) = renewable_kwh(t);
storage_kg.up(t) = storage_capacity_kg;
Model dispatch_lp /objective, energy_balance, hydrogen_balance, terminal/;
Model dispatch_milp /objective, energy_balance, hydrogen_balance, terminal, on_upper, on_lower/;
$ifthenI %mode% == lp
solve dispatch_lp using lp minimizing total_cost;
abort$(dispatch_lp.solvestat <> 1 or dispatch_lp.modelstat <> 1)
    'LP did not solve to proven optimality', dispatch_lp.solvestat, dispatch_lp.modelstat;
$elseifI %mode% == milp
solve dispatch_milp using mip minimizing total_cost;
abort$(dispatch_milp.solvestat <> 1 or dispatch_milp.modelstat <> 1)
    'MILP did not solve to proven optimality', dispatch_milp.solvestat, dispatch_milp.modelstat;
$else
$abort 'Use --mode=lp or --mode=milp'
$endif
display total_cost.l, production_kg.l, grid_kwh.l, renewable_used_kwh.l, storage_kg.l;
