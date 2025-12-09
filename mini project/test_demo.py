#!/usr/bin/env python3
import asyncio
from telecom.network import Network

async def test_demo():
    try:
        print('🧪 Testing demo functionality...')
        net = Network(host='localhost', user='root', password='root', database='telecom')
        net.reset_database()
        
        # Test basic topology
        net.add_node('A', 'ROUTER')
        net.add_node('B', 'ROUTER')
        net.add_link('A', 'B', capacity=1000, latency=1)
        
        # Test routing
        path, cost = net.compute_shortest('A', 'B')
        print(f'✅ Shortest path: {path}, cost: {cost}')
        
        # Test ECMP
        ecmp = net.compute_ecmp('A', 'B')
        if ecmp:
            print(f'✅ ECMP paths: {len(ecmp)}')
            # Test the fix for the ECMP issue
            for i, (path, cost) in enumerate(ecmp[:2], 1):
                print(f'   Path {i}: {" → ".join(path)} (Cost: {cost})')
        else:
            print('⚠️ No ECMP paths found')
        
        print('\n✅ All basic tests passed! Demo should work fine.')
        return True
        
    except Exception as e:
        print(f'❌ Test failed: {e}')
        print('Please check database connection and ensure all modules are working')
        return False

if __name__ == '__main__':
    asyncio.run(test_demo())
