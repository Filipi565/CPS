class File
{
    public File(String path, String mode);
    public ~File();

    public int Write(String value);
    public int Write(short value);
    public int Write(byte value);
    public int Write(long value);
    public int Write(int value);

    public int Write(ushort value);
    public int Write(sbyte value);
    public int Write(ulong value);
    public int Write(uint value);

    public int WriteLine(String value);
    public int WriteLine(short value);
    public int WriteLine(byte value);
    public int WriteLine(long value);
    public int WriteLine(int value);

    public int WriteLine(ushort value);
    public int WriteLine(sbyte value);
    public int WriteLine(ulong value);
    public int WriteLine(uint value);

    public void ReadLine(String! &output);

    private IntPtr _fileobj;
}

extern File Stdout;
extern File Stderr;
extern File Stdin;