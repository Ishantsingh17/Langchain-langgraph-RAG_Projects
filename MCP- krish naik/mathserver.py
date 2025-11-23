from mcp.server.fastmcp import FastMCP

mcp=FastMCP()

@mcp.tool()
def add(a:int,b:int)->int:
    """
    Add two numbers together
    """
    return a+b



@mcp.tool()
def multiply(a:int,b:int)->int:
    """
    multiply two numbers
    """
    return a*b
# The transport="stdio" argument tells the server to:
#Use standard input and output(stdin and stdout) to receive and respond to tool function calls 
#This is useful for testing and debugging
#It allows you to interact with the server using the command line
#For example, you can use the following command to add two numbers:
#echo '{"jsonrpc":"2.0","id":1,"method":"mcp.request","params":{"tool":"add","params":{"a":1,"b":2}}}' | python mathserver.py
#This will output the result of the addition

if __name__=="__main__":
    mcp.run(transport="stdio")