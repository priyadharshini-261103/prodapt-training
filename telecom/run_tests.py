"""
Test runner script with setup validation
"""
import unittest
import sys
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel

console = Console()

def check_database():
    """Check database connectivity and schema"""
    load_dotenv()
    
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'network_simulation')
        )
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            return True, len(tables)
    except Error as e:
        return False, str(e)
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'mysql-connector-python',
        'networkx',
        'matplotlib',
        'pyvis',
        'scapy',
        'python-dotenv',
        'rich',
        'netmiko',
        'paramiko',
        'pyyaml'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    return len(missing_packages) == 0, missing_packages

def run_tests():
    """Run all unit tests"""
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = 'tests'
    suite = loader.discover(start_dir, pattern="test_*.py")
    
    # Run tests with verbosity
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)

def main():
    console.print(Panel.fit("Network Simulation System - Test Runner", style="bold magenta"))
    
    # Check dependencies
    console.print("\n[bold]Checking dependencies...[/bold]")
    deps_ok, missing_packages = check_dependencies()
    if not deps_ok:
        console.print("[red]Missing required packages:[/red]")
        for package in missing_packages:
            console.print(f"  - {package}")
        console.print("\nInstall missing packages using:")
        console.print("[yellow]pip install -r requirements.txt[/yellow]")
        return

    console.print("[green]✓ All required packages are installed[/green]")

    # Check database
    console.print("\n[bold]Checking database connection...[/bold]")
    db_ok, db_info = check_database()
    if not db_ok:
        console.print(f"[red]Database connection failed: {db_info}[/red]")
        console.print("\nMake sure to:")
        console.print("1. Start your MySQL server")
        console.print("2. Run the database initialization script:")
        console.print("[yellow]python database/init_db.py[/yellow]")
        console.print("3. Check your .env file configuration")
        return

    console.print(f"[green]✓ Database connected successfully ({db_info} tables found)[/green]")

    # Run tests
    console.print("\n[bold]Running tests...[/bold]")
    result = run_tests()

    # Show summary
    console.print("\n[bold]Test Summary:[/bold]")
    console.print(f"Tests run: {result.testsRun}")
    console.print(f"[green]Successes: {result.testsRun - len(result.failures) - len(result.errors)}[/green]")
    if result.failures:
        console.print(f"[red]Failures: {len(result.failures)}[/red]")
    if result.errors:
        console.print(f"[red]Errors: {len(result.errors)}[/red]")

if __name__ == "__main__":
    main()
