import java.io.*;
import java.nio.file.Files;
import org.apache.hadoop.fs.*;
import org.apache.hadoop.fs.permission.FsPermission;

// Local Windows demo only. Directories inherit their Windows ACLs.
public class WindowsLocalFS extends LocalFileSystem {
    public WindowsLocalFS() { super(new WindowsRawFS()); }
    public static class WindowsRawFS extends RawLocalFileSystem {
        @Override public boolean mkdirs(Path path) throws IOException { return mkdirs(path, null); }
        @Override public void setPermission(Path path, FsPermission mode) { /* Windows ACLs are inherited. */ }
        @Override public boolean mkdirs(Path path, FsPermission mode) throws IOException {
            Files.createDirectories(pathToFile(path).toPath());
            return true;
        }
        @Override public FileStatus[] listStatus(Path path) throws IOException {
            FileStatus status = getFileStatus(path);
            if (!status.isDirectory()) return new FileStatus[]{status};
            java.util.List<FileStatus> files = new java.util.ArrayList<>();
            try (var stream = Files.newDirectoryStream(pathToFile(path).toPath())) {
                for (var entry : stream) {
                    try { files.add(getFileStatus(new Path(path, entry.getFileName().toString()))); }
                    catch (FileNotFoundException ignored) { /* concurrent removal */ }
                }
            }
            return files.toArray(new FileStatus[0]);
        }
    }
}
