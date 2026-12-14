from builder.disk.filesystem.creator import FileSystemCreator
from builder.lib.config import ArchBuilderConfigError


class FatCreator(FileSystemCreator):
	def create(self):
		cmds: list[str] = ["mkfs.fat"]
		bits: int = 0
		match self.fstype:
			case "vfat": bits = 32
			case "fat12": bits = 12
			case "fat16": bits = 16
			case "fat32": bits = 32
			case "msdos": bits = 16
			case _: raise ArchBuilderConfigError("unknown fat type")
		cmds.append(f"-F{bits}")
		if "fsname" in self.config: cmds.extend(["-n", self.config["fsname"]])
		if "fsvolid" in self.config: cmds.extend(["-i", self.config["fsvolid"]])
		sector = self.builder.builder.sector
		cmds.extend(["-S", str(sector)])
		# mkfs.fat only sees a loop device and cannot tell where the partition
		# starts on the disk, so it would record zero hidden sectors.
		offset, image = 0, self.builder.builder
		while image is not None:
			offset += image.offset
			image = image.parent
		hidden = offset // sector
		if 0 < hidden <= 0xFFFFFFFF and offset % sector == 0:
			cmds.extend(["-h", str(hidden)])
		cmds.append(self.device)
		ret = self.ctx.run_external(cmds)
		if ret != 0: raise OSError("mkfs.fat failed")
