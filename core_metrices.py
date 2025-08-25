import csv
import sys
import os

def parse_and_calculate_metrics(input_file_path):
    """
    Parses a CSV file from 'perf stat', calculates performance metrics,
    and returns them as a dictionary.

    Args:
        input_file_path (str): The path to the input CSV file.

    Returns:
        dict: A dictionary of the calculated performance metrics.
              Returns None if the file cannot be processed.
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

    # --- Calculation ---
    metrics = {}
    def safe_divide(numerator, denominator):
        return (numerator / denominator) * 100 if denominator else 0.0

    try:
        # L1 Instruction Cache Miss Percentage
        ic_loads = events.get('icache_64b.iftag_hit', 0) + events.get('icache_64b.iftag_miss', 0)
        metrics['IC_Miss_Percentage'] = safe_divide(events.get('L1-icache-load-misses', 0), ic_loads)

        # L1 Data Cache Miss Percentage
        metrics['DC_Miss_Percentage'] = safe_divide(events.get('L1-dcache-load-misses', 0), events.get('L1-dcache-loads', 0))

        # L2 Miss Percentage
        metrics['L2_Miss_Percentage'] = safe_divide(events.get('l2_rqsts.miss', 0), events.get('l2_rqsts.references', 0))

        # L3 Miss Percentage
        metrics['L3_Miss_Percentage'] = safe_divide(events.get('LLC-load-misses', 0), events.get('LLC-loads', 0))

        # L2 Miss Rate from IC Misses
        metrics['L2_Miss_Rate_from_IC_Miss'] = safe_divide(events.get('l2_rqsts.code_rd_miss', 0), events.get('L1-icache-load-misses', 0))

        # L2 Miss Rate from DC Misses
        metrics['L2_Miss_Rate_from_DC_Miss'] = safe_divide(events.get('l2_rqsts.demand_data_rd_miss', 0), events.get('L1-dcache-load-misses', 0))
    except KeyError as e:
        print(f"Warning: A required event is missing from the input file: {e}")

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
            writer.writerow(['Metric', 'Value (%)'])  # Header
            for key, value in metrics.items():
                writer.writerow([key, f"{value:.4f}"])
        print(f"Successfully wrote calculated metrics to '{output_file_path}'")
    except Exception as e:
        print(f"Error writing to output file {output_file_path}: {e}")

def main():
    """
    Main function to drive the script.
    """
    if len(sys.argv) != 3:
        print("Usage: python your_script_name.py <input_csv_file> <output_csv_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    calculated_metrics = parse_and_calculate_metrics(input_file)

    if calculated_metrics:
        write_output_csv(output_file, calculated_metrics)

if __name__ == "__main__":
    main()
