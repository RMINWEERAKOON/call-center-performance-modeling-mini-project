PERFORMANCE MODELING MINI PROJECT
CALL CENTER SIMULATION WITH LIMITED AGENTS

MODULE
Performance Modeling

PROJECT DESCRIPTION

This mini project studies the performance of a call center system with a limited number of agents.
The goal is to understand how customer waiting time, queue length, and agent utilization change under different conditions.

A simulation model was developed using Python and the SimPy library. The model represents incoming calls, waiting queues, and agents who serve customers on a first-come, first-served basis.

OBJECTIVES

Model a real-world call center as a queueing system

Measure customer waiting time and queue length

Analyze agent utilization under different workloads

Identify performance bottlenecks

Evaluate the impact of staffing and call arrival rates

SYSTEM OVERVIEW

Calls arrive randomly over time

A fixed number of agents handle calls

If agents are busy, calls wait in a queue

The simulation runs for 480 minutes (8 hours)

MODELING APPROACH

Type: Discrete-event simulation

Tool: Python with SimPy

Arrival process: Exponential distribution

Service time: Exponential distribution

Queue discipline: First-Come, First-Served (FCFS)

SCENARIOS TESTED

Baseline

Agents: 3

Arrival rate: 1.0 calls per minute

More Agents

Agents: 5

Arrival rate: 1.0 calls per minute

Surge Calls

Agents: 3

Arrival rate: 1.2 calls per minute

DATA GENERATED

The simulation generates its own data, including:

Call-level data (CSV):

Call ID

Agent number

Arrival time

Service start time

Waiting time

Service time

Finish time

Agent-level data (CSV):

Customers served

Total busy time

Average service time

RESULTS

The results show that:

Adding more agents greatly reduces waiting time and queue length

Higher arrival rates cause long queues and system overload

Agent utilization close to 1.0 indicates an unstable system

FILES IN THIS REPOSITORY

call_center_simulation.py
call_details_.csv
agent_stats_.csv
wait_times.png
queue_length.png
utilization.png
Mini_Project_Report.pdf
README.txt

HOW TO RUN

Install required libraries:
pip install simpy matplotlib numpy

Run the simulation:
python call_center_simulation.py

LIMITATIONS AND FUTURE WORK

Assumes exponential arrival and service times

Does not consider call priorities or skill-based agents

Future improvements may include dynamic arrivals and optimized staffing

AUTHOR

Student: R.M.I.N.Weerakoon 
Reg No : 421420224
Degree: BSc (Hons) in Software Engineering
Module: Performance Modeling