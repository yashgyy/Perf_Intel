import csv
import sys
import os

def parse_bandwidth_csv(input_file_path):
    """
    Parses a CSV file containing bandwidth-related perf events.

    Args:
        input_file_path (str): The path to the input CSV file.

    Returns:
        dict: A dictionary of event counts, or None if the file is invalid.
    """
    if not os.path.exists(input_file_path):
        print(f"Error: Input file not found at '{input_file_path}'")
        return None

    events = {}
    try:
        with open(input_file_path, 'r') as f:
            # Filter out comment lines and empty lines
            reader = csv.reader(filter(lambda row: row.strip() and not row.strip().startswith('#'), f))
            for row in reader:
                try:
                    value_str = row[0].strip()
                    event_name = row[2].strip()

                    if '<not supported>' in value_str:
                        events[event_name] = 0
                    else:
                        events[event_name] = int(value_str)
                except (IndexError, ValueError):
                    # Ignore lines that don't fit the expected event format
                    continue
    except Exception as e:
        print(f"Error processing file {input_file_path}: {e}")
        return None

    if not events:
        print("Error: No valid perf events were found in the input file.")
        return None

    return events

def calculate_bandwidth(events, time_elapsed):
    """
    Calculates memory bandwidth in GB/s from raw perf event counts.

    Args:
        events (dict): A dictionary of event names to their integer counts.
        time_elapsed (float): The total duration of the perf run in seconds.

    Returns:
        dict: A dictionary containing the calculated bandwidth metrics.
    """
    metrics = {}
    BYTES_PER_CAS = 64
    GIGABYTE = 1024**3
    
    def safe_divide(numerator, denominator):
        return numerator / denominator if denominator else 0.0

    try:
        # Read Bandwidth
        read_bytes = events.get('unc_m_cas_count.rd_reg', 0) * BYTES_PER_CAS
        metrics['Read_Bandwidth_GBs'] = safe_divide(read_bytes, time_elapsed * GIGABYTE)
        
        # Write Bandwidth
        write_bytes = events.get('unc_m_cas_count.wr_wmm', 0) * BYTES_PER_CAS
        metrics['Write_Bandwidth_GBs'] = safe_divide(write_bytes, time_elapsed * GIGABYTE)
        
        # Total Bandwidth
        total_bytes = events.get('unc_m_cas_count.all', 0) * BYTES_PER_CAS
        metrics['Total_Bandwidth_GBs'] = safe_divide(total_bytes, time_elapsed * GIGABYTE)
    
    except KeyError as e:
        print(f"Calculation error: A required event key was not found: {e}")
        return {}
        
    return metrics

def write_output_csv(output_file_path, metrics):
    """
    Writes the calculated metrics to a new CSV file.

    Args:
        output_file_path (str): The path for the output CSV file.
        metrics (dict): The dictionary of calculated metrics.
    """
    try:
        with open(output_file_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Bandwidth_Metric', 'Value (GB/s)'])  # Header
            for key, value in metrics.items():
                writer.writerow([key, f"{value:.4f}"])
        print(f"Successfully wrote calculated bandwidth to '{output_file_path}'")
    except Exception as e:
        print(f"Error writing to output file {output_file_path}: {e}")

def main():
    """
    Main function to drive the script.
    """
    if len(sys.argv) != 3:
        print("Usage: python your_script_name.py <input.csv> <output.csv>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    # The duration is now hardcoded to 300 seconds.
    duration = 300.0

    events = parse_bandwidth_csv(input_file)
    
    if events:
        calculated_metrics = calculate_bandwidth(events, duration)
        if calculated_metrics:
            write_output_csv(output_file, calculated_metrics)

if __name__ == "__main__":
    main()