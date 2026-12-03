output "public_ip" {
  value = azurerm_public_ip.test.ip_address
}

output "ssh_command" {
  value = "ssh azureuser@${azurerm_public_ip.test.ip_address}"
}

output "deallocate_command" {
  value = "az vm deallocate --resource-group ${azurerm_resource_group.test.name} --name ${azurerm_linux_virtual_machine.test.name}"
}