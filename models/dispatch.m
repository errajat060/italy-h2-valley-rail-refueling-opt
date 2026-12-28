% Illustrative LP counterpart. Requires MATLAB Optimization Toolbox.
% Run: matlab -batch "run('models/dispatch.m')" from the repository root.
% H2 LHV 33.3 kWh/kg; HHV 39.4 kWh/kg. The 50 kWh/kg below is
% electricity input per kg, not an efficiency on either heating-value basis.
root = fileparts(fileparts(mfilename('fullpath')));
data = readtable(fullfile(root, 'data', 'illustrative_day.csv'));
n = height(data);
specific_energy_kwh_per_kg = 50;
production_capacity_kg = 30;
storage_capacity_kg = 150;
initial_storage_kg = 100;
production_cost_eur_per_kg = 0.30;
demand_kg = data.rail_demand_kg + data.bus_demand_kg;
% Decision blocks: production_kg, grid_kwh, renewable_used_kwh, storage_kg.
f = [production_cost_eur_per_kg*ones(n,1); data.grid_price_eur_per_kwh; zeros(2*n,1)];
Aeq = zeros(2*n+1, 4*n);
beq = zeros(2*n+1, 1);
for t = 1:n
    Aeq(t,t) = -specific_energy_kwh_per_kg;
    Aeq(t,n+t) = 1;
    Aeq(t,2*n+t) = 1;
    Aeq(n+t,t) = -1;
    Aeq(n+t,3*n+t) = 1;
    if t > 1
        Aeq(n+t,3*n+t-1) = -1;
        beq(n+t) = -demand_kg(t);
    else
        beq(n+t) = initial_storage_kg - demand_kg(t);
    end
end
Aeq(end,end) = 1;
beq(end) = initial_storage_kg;
lb = zeros(4*n,1);
ub = [production_capacity_kg*ones(n,1); inf(n,1); data.renewable_kwh; storage_capacity_kg*ones(n,1)];
[x, total_cost, exitflag] = linprog(f, [], [], Aeq, beq, lb, ub);
if exitflag <= 0
    error('Dispatch optimization failed, exit flag %d.', exitflag);
end
production_kg = x(1:n);
grid_kwh = x(n+1:2*n);
renewable_used_kwh = x(2*n+1:3*n);
storage_kg = x(3*n+1:4*n);
disp(table(data.hour, demand_kg, production_kg, grid_kwh, renewable_used_kwh, storage_kg));
fprintf('Illustrative operating cost: EUR %.2f\n', total_cost);
