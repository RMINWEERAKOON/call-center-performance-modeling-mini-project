# call_center_simulation.py

import simpy
import random
import matplotlib.pyplot as plt
import numpy as np
import csv

class CallCenter: # Encapsulates environment, agent resource, and statistics.
    """
    Call Center Simulation Class
    Models a call center with limited agents using SimPy discrete-event simulation.

    Parameters:
    env -- SimPy environment
    num_agents -- Number of concurrent agents/servers
    arrival_rate -- Average number of calls arriving per minute
    service_time_mean -- Average service time per call (minutes)
    """
    def __init__(self, env, num_agents, arrival_rate, service_time_mean):
        self.env = env #SimPy environment manages the simulation timeline.
        self.agents = simpy.Resource(env, num_agents) #Resource pool (think of agents as servers). Only a fixed number can serve at once.
        self.arrival_rate = arrival_rate 
        self.service_time_mean = service_time_mean
        self.wait_times = [] #List to collect how long each customer waits.
        self.in_queue = [] #Tracks queue size at each customer arrival.
        self.agent_busy_times = [0] * num_agents  # List that will hold total busy time (for each agent), For utilization calculation
        self.agent_customers_served = [0] * num_agents
        self.agent_total_service = [0.0] * num_agents
        self.call_records = []  # New: store full call details


    def customer(self, customer_id): #Handles customer wait and service lifecycle.
        arrival_time = self.env.now #Marks when customer enters.
        with self.agents.request() as request: #Customer requests an agent. If all are busy, will wait in queue.
            # What time did customer get in queue?
            yield request #Pauses until agent available
            wait = self.env.now - arrival_time #Calculates how long customer waited before being served, adds to wait_times
            start_service = self.env.now
            self.wait_times.append(wait)
            current_agent = self._get_free_agent()
            service_time = random.expovariate(1 / self.service_time_mean) #Random (exponential) duration the agent is busy with this customer.
            # Agent becomes busy
            self.agent_busy_times[current_agent] += service_time #Update how long agent worked.
            self.agent_total_service[current_agent] += service_time
            self.agent_customers_served[current_agent] += 1
            finish_service = start_service + service_time
            # Log record for CSV
            self.call_records.append({
                'Call ID': customer_id,
                'Agent': current_agent + 1,
                'Arrival Time': round(arrival_time, 2),
                'Service Start': round(start_service, 2),
                'Wait Time': round(wait, 2),
                'Service Time': round(service_time, 2),
                'Finish Time': round(finish_service, 2)
            })
            yield self.env.timeout(service_time) #Simulation waits until service done
            # Agent is now free

    def arrivals(self): #Generates customer arrivals based on configured rate.
        customer_id = 0
        while True: #continually generates new customers.
            interarrival = random.expovariate(self.arrival_rate) #Random time between arrivals (smaller means busier center).
            yield self.env.timeout(interarrival)
            customer_id += 1
            self.in_queue.append(len(self.agents.queue)) #tracks queue length at each arrival
            self.env.process(self.customer(customer_id)) # Launches a new customer process into the simulation.

    def _get_free_agent(self):
        # Simulate assigning agent (for utilization statistics only)
        # Naive implementation: just pick a random agent
        return random.randint(0, len(self.agent_busy_times) - 1)

def run_experiment(num_agents, arrival_rate, service_time_mean, sim_minutes=480): #Runs the simulation with chosen parameters and returns key metrics.
    env = simpy.Environment() #Creates the simulation environment 
    call_center = CallCenter(env, num_agents, arrival_rate, service_time_mean) #Instantiates the CallCenter with chosen parameters
    env.process(call_center.arrivals()) #Starts arrival process: Launches continuous customer arrivals.
    env.run(until=sim_minutes) #Runs simulation: for the specified number of minutes (default 480, or 8 hours).
    busy = call_center.agent_busy_times 
    utilization = [b / sim_minutes for b in busy] #Calculates agent utilization: Divide each agent's total busy time by total simulation time.
    return { #returns summary statistics for further analysis and plotting
        'wait_times': call_center.wait_times,
        'utilization': utilization,
        'max_queue': max(call_center.in_queue) if call_center.in_queue else 0,
        'agent_customers_served': call_center.agent_customers_served,
        'agent_busy_times': call_center.agent_busy_times,
        'agent_total_service': call_center.agent_total_service,
        'call_records': call_center.call_records 
    }
def save_agent_stats_to_csv(agent_customers_served, agent_busy_times, agent_total_service, scenario_label):
    filename = f"agent_stats_{scenario_label.lower().replace(' ', '_')}.csv"
    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)
        # Header
        writer.writerow(["Agent#", "Customers Served", "Total Busy Time (min)", "Avg Service Time (min)"])
        for idx, (served, busy, total_service) in enumerate(zip(agent_customers_served, agent_busy_times, agent_total_service)):
            avg_service = total_service / served if served > 0 else 0
            writer.writerow([idx+1, served, round(busy, 2), round(avg_service, 2)])
    print(f"Agent stats saved to {filename}")

def save_call_records_to_csv(call_records, scenario_label):
    filename = f"call_details_{scenario_label.lower().replace(' ', '_')}.csv"
    # Only save if there are records
    if call_records:
        with open(filename, mode="w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=call_records[0].keys())
            writer.writeheader()
            writer.writerows(call_records)
        print(f"Call details saved to {filename}")
    else:
        print("No call records to save.")


    

def summarize_and_plot(results, scenario_labels):
    avg_waits = [sum(r['wait_times']) / len(r['wait_times']) for r in results]
    max_queues = [r['max_queue'] for r in results]
    utilizations = [sum(r['utilization']) / len(r['utilization']) for r in results]

    # --- Average Wait Time Bar Chart ---
    plt.figure()
    bars = plt.bar(scenario_labels, avg_waits, color='cornflowerblue')
    plt.ylabel('Average Customer Wait Time (mins)')
    plt.title('Average Wait Times per Scenario')
    plt.tight_layout()
    # Value labels on each bar
    for bar, value in zip(bars, avg_waits):
        plt.text(
            bar.get_x() + bar.get_width()/2,
            bar.get_height(),
            f'{value:.2f}',
            ha='center', va='bottom', fontweight='bold', color='black'
        )
    plt.savefig('wait_times.png')
    plt.show()

    # --- Max Queue Length Bar Chart ---
    plt.figure()
    bars_max = plt.bar(scenario_labels, max_queues, color='orange')
    plt.ylabel('Maximum Queue Length')
    plt.title('Max Queue Length per Scenario')
    plt.tight_layout()
    for bar, value in zip(bars_max, max_queues):
        plt.text(
            bar.get_x() + bar.get_width()/2,
            bar.get_height(),
            f'{int(value)}',
            ha='center', va='bottom', fontweight='bold', color='black'
        )
    plt.savefig('queue_length.png')
    plt.show()

    # --- Agent Utilization Bar Chart ---
    plt.figure()
    bars_util = plt.bar(scenario_labels, utilizations, color='green')
    plt.ylabel('Average Agent Utilization')
    plt.title('Agent Utilization per Scenario')
    plt.tight_layout()
    for bar, value in zip(bars_util, utilizations):
        plt.text(
            bar.get_x() + bar.get_width()/2,
            bar.get_height(),
            f'{value:.2f}',
            ha='center', va='bottom', fontweight='bold', color='black'
        )
    plt.savefig('utilization.png')
    plt.show()

    return avg_waits, max_queues, utilizations

if __name__ == '__main__':
    # Define experiment scenarios
    scenarios = [
        { 'num_agents': 3, 'arrival_rate': 1.0, 'service_time_mean': 3, 'label': 'Baseline' },
        { 'num_agents': 5, 'arrival_rate': 1.0, 'service_time_mean': 3, 'label': 'More Agents' },
        { 'num_agents': 3, 'arrival_rate': 1.2, 'service_time_mean': 3, 'label': 'Surge Calls' }
    ]
    results = []
    labels = []
    for sc in scenarios:
        print(f"Running: {sc['label']}")
        out = run_experiment(sc['num_agents'], sc['arrival_rate'], sc['service_time_mean'], sim_minutes=480)
        print(f"{sc['label']}: Avg wait={sum(out['wait_times'])/len(out['wait_times']):.2f} mins,"
              f" Max Queue={out['max_queue']}, "
              f"Avg Utilization={sum(out['utilization'])/len(out['utilization']):.2f}")
        results.append(out)
        labels.append(sc['label'])
         # Save per-agent stats to CSV
        save_agent_stats_to_csv(
        out['agent_customers_served'],
        out['agent_busy_times'],
        out['agent_total_service'],
        sc['label'] )
        # Save per-agent stats to CSV
        save_call_records_to_csv(out['call_records'], sc['label'])
    # Visualize and summarize
    avg_waits, max_queues, utilizations = summarize_and_plot(results, labels)
   
