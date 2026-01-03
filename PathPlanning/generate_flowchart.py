from graphviz import Digraph

def create_flowchart():
    dot = Digraph(comment='Logistics Planner Algorithm Flowchart')
    dot.attr(rankdir='TB', size='10')

    # Define nodes
    dot.node('Start', 'Start', shape='oval', style='filled', fillcolor='lightgrey')
    dot.node('LoadData', 'Load CSV Data\nBuild Graph', shape='box')
    dot.node('Init', 'Initialize:\nall_paths = []\npath = []', shape='box')
    dot.node('CallDFS', 'Call _dfs_backtrack(Start, End)', shape='box')
    
    # Backtracking Function Nodes
    dot.node('EnterDFS', 'Enter _dfs_backtrack', shape='ellipse')
    dot.node('AddNode', 'Add Current Node to Path\n(Make Choice)', shape='box')
    dot.node('CheckEnd', 'Current Node == Target?', shape='diamond')
    dot.node('SavePath', 'Save Copy of Path to all_paths', shape='box')
    dot.node('IterNeighbors', 'For each Neighbor of Current Node', shape='hexagon')
    dot.node('CheckCycle', 'Neighbor in Path?', shape='diamond')
    dot.node('Recurse', 'Recursive Call:\n_dfs_backtrack(Neighbor)', shape='box')
    dot.node('Backtrack', 'Remove Current Node from Path\n(Undo Choice/Backtrack)', shape='box')
    dot.node('Return', 'Return to Previous Caller', shape='ellipse')

    # Post-Processing Nodes
    dot.node('CalcMetrics', 'Calculate Metrics for all paths\n(Cost, Time, Reliability)', shape='box')
    dot.node('Filter', 'Filter Paths:\nReliability >= 0.80?', shape='diamond')
    dot.node('Sort', 'Sort Valid Paths by Cost', shape='box')
    dot.node('Output', 'Output Optimal Path', shape='parallelogram')
    dot.node('End', 'End', shape='oval', style='filled', fillcolor='lightgrey')

    # Define edges
    dot.edge('Start', 'LoadData')
    dot.edge('LoadData', 'Init')
    dot.edge('Init', 'CallDFS')
    dot.edge('CallDFS', 'EnterDFS')
    
    # Backtracking Logic
    dot.edge('EnterDFS', 'AddNode')
    dot.edge('AddNode', 'CheckEnd')
    
    dot.edge('CheckEnd', 'SavePath', label='Yes')
    dot.edge('SavePath', 'Backtrack') # After finding path, we still backtrack to find others
    
    dot.edge('CheckEnd', 'IterNeighbors', label='No')
    
    dot.edge('IterNeighbors', 'CheckCycle')
    dot.edge('CheckCycle', 'Recurse', label='No (Safe)')
    dot.edge('Recurse', 'EnterDFS') # Recursion conceptually goes to start of function
    
    # Return from recursion resumes loop
    # Ideally, recursion return connects back to the loop
    # But in flowchart, we can simplify:
    dot.edge('CheckCycle', 'IterNeighbors', label='Yes (Cycle)')
    
    # When loop finishes
    dot.edge('IterNeighbors', 'Backtrack', label='No more neighbors')
    
    dot.edge('Backtrack', 'Return')
    
    # Main flow continues after initial CallDFS returns
    dot.edge('Return', 'CalcMetrics', label='Initial Call Returns')
    
    dot.edge('CalcMetrics', 'Filter')
    dot.edge('Filter', 'Sort', label='Yes')
    dot.edge('Filter', 'Output', label='No Valid Paths?') # Simplified
    
    dot.edge('Sort', 'Output')
    dot.edge('Output', 'End')

    # Render
    output_filename = 'algorithm_flowchart'
    dot.render(output_filename, view=False, format='png')
    print(f"Flowchart generated: {output_filename}.png")
    print(f"Source file: {output_filename}")

if __name__ == '__main__':
    create_flowchart()
